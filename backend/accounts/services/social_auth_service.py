"""Server-side verification of third-party sign-in credentials."""
import base64
import json
import logging
import time
from typing import Any

import requests
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from django.conf import settings
from google.auth.transport.requests import Request as GoogleAuthRequest
from google.oauth2 import id_token

logger = logging.getLogger(__name__)

APPLE_KEYS_URL = "https://appleid.apple.com/auth/keys"
FACEBOOK_DEBUG_TOKEN_URL = "https://graph.facebook.com/debug_token"
FACEBOOK_ME_URL = "https://graph.facebook.com/me"
HTTP_TIMEOUT_SECONDS = 5
APPLE_JWKS_CACHE_SECONDS = 3600
_apple_jwks: dict[str, Any] = {"expires_at": 0, "keys": []}


class SocialAuthVerificationError(ValueError):
    """Raised when a social provider credential cannot be trusted."""


def _decode_jwt_segment(segment: str) -> bytes:
    """Decode a base64url-encoded JWT segment."""
    return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))


def _apple_signing_keys() -> list[dict[str, Any]]:
    """Fetch and briefly cache Apple's public signing keys."""
    if _apple_jwks["expires_at"] > time.monotonic():
        return _apple_jwks["keys"]

    response = requests.get(APPLE_KEYS_URL, timeout=HTTP_TIMEOUT_SECONDS)
    response.raise_for_status()
    keys = response.json().get("keys", [])
    if not isinstance(keys, list):
        raise SocialAuthVerificationError("Apple signing keys response is invalid")

    _apple_jwks.update(
        keys=keys,
        expires_at=time.monotonic() + APPLE_JWKS_CACHE_SECONDS,
    )
    return keys


def _verify_apple_token(token: str) -> str:
    """Verify Apple's JWT signature and identity claims, returning its email."""
    client_ids = {
        client_id.strip()
        for client_id in getattr(settings, "APPLE_SIGN_IN_CLIENT_IDS", "").split(",")
        if client_id.strip()
    }
    if not client_ids:
        raise SocialAuthVerificationError("Apple sign-in is not configured")

    try:
        encoded_header, encoded_payload, encoded_signature = token.split(".")
        header = json.loads(_decode_jwt_segment(encoded_header))
        claims = json.loads(_decode_jwt_segment(encoded_payload))
        if header.get("alg") != "RS256" or not header.get("kid"):
            raise SocialAuthVerificationError("Apple token signing algorithm is invalid")

        key_data = next(
            (key for key in _apple_signing_keys() if key.get("kid") == header["kid"]),
            None,
        )
        if not key_data or key_data.get("kty") != "RSA":
            raise SocialAuthVerificationError("Apple token signing key was not found")

        public_key = rsa.RSAPublicNumbers(
            int.from_bytes(_decode_jwt_segment(key_data["e"]), "big"),
            int.from_bytes(_decode_jwt_segment(key_data["n"]), "big"),
        ).public_key()
        signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
        public_key.verify(
            _decode_jwt_segment(encoded_signature),
            signing_input,
            padding.PKCS1v15(),
            hashes.SHA256(),
        )

        now = time.time()
        audience = claims.get("aud")
        audiences = {audience} if isinstance(audience, str) else set(audience or [])
        email_verified = claims.get("email_verified")
        if (
            claims.get("iss") != "https://appleid.apple.com"
            or not audiences.intersection(client_ids)
            or not isinstance(claims.get("exp"), (int, float))
            or claims["exp"] <= now
            or not claims.get("sub")
            or not claims.get("email")
            or str(email_verified).lower() != "true"
        ):
            raise SocialAuthVerificationError("Apple token claims are invalid")
        return claims["email"].strip().lower()
    except SocialAuthVerificationError:
        raise
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        raise SocialAuthVerificationError("Apple token is malformed") from error
    except Exception as error:
        logger.warning("Apple token verification failed (%s)", type(error).__name__)
        raise SocialAuthVerificationError("Apple token verification failed") from error


def _verify_facebook_token(token: str) -> str:
    """Validate a Facebook user token against this app and retrieve its email."""
    app_id = getattr(settings, "FACEBOOK_APP_ID", "")
    app_secret = getattr(settings, "FACEBOOK_APP_SECRET", "")
    if not app_id or not app_secret:
        raise SocialAuthVerificationError("Facebook sign-in is not configured")

    try:
        debug_response = requests.get(
            FACEBOOK_DEBUG_TOKEN_URL,
            params={
                "input_token": token,
                "access_token": f"{app_id}|{app_secret}",
            },
            timeout=HTTP_TIMEOUT_SECONDS,
        )
        debug_response.raise_for_status()
        token_data = debug_response.json().get("data", {})
        if (
            not token_data.get("is_valid")
            or str(token_data.get("app_id")) != str(app_id)
            or not token_data.get("user_id")
        ):
            raise SocialAuthVerificationError("Facebook access token is invalid")

        profile_response = requests.get(
            FACEBOOK_ME_URL,
            params={"fields": "id,email"},
            headers={"Authorization": f"Bearer {token}"},
            timeout=HTTP_TIMEOUT_SECONDS,
        )
        profile_response.raise_for_status()
        profile = profile_response.json()
        if profile.get("id") != str(token_data["user_id"]):
            raise SocialAuthVerificationError("Facebook token identity is invalid")
        email = profile.get("email")
        if not email:
            raise SocialAuthVerificationError("Facebook did not provide an email")
        return email.strip().lower()
    except SocialAuthVerificationError:
        raise
    except (KeyError, TypeError, ValueError) as error:
        raise SocialAuthVerificationError("Facebook response is invalid") from error
    except requests.RequestException as error:
        logger.warning("Facebook token verification request failed (%s)", type(error).__name__)
        raise SocialAuthVerificationError("Facebook token verification failed") from error


def verify_social_identity(provider: str, token: str, requested_email: str) -> str:
    """Verify provider credentials and ensure the requested email matches.

    Returns the normalized email asserted by the provider. The email in the request
    is only a consistency check; it is never treated as proof of identity.
    """
    provider = (provider or "").strip().lower()
    if not token or not requested_email:
        raise SocialAuthVerificationError("Social credentials are required")

    try:
        if provider == "google":
            client_id = getattr(settings, "GOOGLE_SIGN_IN_WEB_CLIENT_ID", "")
            if not client_id:
                raise SocialAuthVerificationError("Google sign-in is not configured")
            claims = id_token.verify_oauth2_token(token, GoogleAuthRequest(), client_id)
            email = claims.get("email", "")
            if not claims.get("email_verified"):
                raise SocialAuthVerificationError("Google email is not verified")
            provider_email = email.strip().lower()
        elif provider == "facebook":
            provider_email = _verify_facebook_token(token)
        elif provider == "apple":
            provider_email = _verify_apple_token(token)
        else:
            raise SocialAuthVerificationError("Social provider is not supported")
    except SocialAuthVerificationError:
        raise
    except Exception as error:
        logger.warning(
            "%s token verification failed (%s)", provider, type(error).__name__
        )
        raise SocialAuthVerificationError("Social token verification failed") from error

    if not provider_email or provider_email != requested_email.strip().lower():
        raise SocialAuthVerificationError("Social email does not match")
    return provider_email