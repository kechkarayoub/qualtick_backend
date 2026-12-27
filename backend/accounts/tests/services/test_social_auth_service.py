"""Tests for provider-token verification."""
import base64
import json
import time
from unittest.mock import Mock, patch

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from django.test import SimpleTestCase, override_settings

from accounts.services.social_auth_service import (
    SocialAuthVerificationError,
    verify_social_identity,
)


def _encode_segment(value):
    """Encode JSON data as a JWT segment."""
    data = value if isinstance(value, bytes) else json.dumps(value).encode("utf-8")
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


class SocialAuthServiceTest(SimpleTestCase):
    """Test provider token verification without live provider requests."""

    def setUp(self):
        self.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        public_numbers = self.private_key.public_key().public_numbers()
        self.apple_key = {
            "kid": "test-key",
            "kty": "RSA",
            "n": _encode_segment(public_numbers.n.to_bytes(256, "big")),
            "e": _encode_segment(public_numbers.e.to_bytes(3, "big")),
        }

    def _apple_token(self, **claim_overrides):
        claims = {
            "iss": "https://appleid.apple.com",
            "aud": "com.qualitick.web",
            "exp": time.time() + 300,
            "iat": time.time(),
            "sub": "apple-user-123",
            "email": "apple@example.com",
            "email_verified": True,
        }
        claims.update(claim_overrides)
        header = _encode_segment({"alg": "RS256", "kid": "test-key"})
        payload = _encode_segment(claims)
        signing_input = f"{header}.{payload}".encode("ascii")
        signature = self.private_key.sign(
            signing_input, padding.PKCS1v15(), hashes.SHA256()
        )
        return f"{header}.{payload}.{_encode_segment(signature)}"

    @override_settings(FACEBOOK_APP_ID="123456", FACEBOOK_APP_SECRET="test-secret")
    @patch("accounts.services.social_auth_service.requests.get")
    def test_facebook_access_token_is_checked_against_configured_app(self, mock_get):
        debug_response = Mock()
        debug_response.json.return_value = {
            "data": {"is_valid": True, "app_id": "123456", "user_id": "fb-1"}
        }
        profile_response = Mock()
        profile_response.json.return_value = {
            "id": "fb-1",
            "email": "Facebook@example.com",
        }
        mock_get.side_effect = [debug_response, profile_response]

        email = verify_social_identity("facebook", "fb-access-token", "facebook@example.com")

        self.assertEqual(email, "facebook@example.com")
        self.assertEqual(mock_get.call_count, 2)
        self.assertEqual(
            mock_get.call_args_list[0].kwargs["params"]["access_token"],
            "123456|test-secret",
        )
        self.assertEqual(
            mock_get.call_args_list[1].kwargs["headers"]["Authorization"],
            "Bearer fb-access-token",
        )

    @override_settings(FACEBOOK_APP_ID="123456", FACEBOOK_APP_SECRET="test-secret")
    @patch("accounts.services.social_auth_service.requests.get")
    def test_facebook_rejects_token_from_another_app(self, mock_get):
        response = Mock()
        response.json.return_value = {
            "data": {"is_valid": True, "app_id": "654321", "user_id": "fb-1"}
        }
        mock_get.return_value = response

        with self.assertRaises(SocialAuthVerificationError):
            verify_social_identity("facebook", "fb-access-token", "facebook@example.com")
        self.assertEqual(mock_get.call_count, 1)

    @override_settings(APPLE_SIGN_IN_CLIENT_IDS="com.qualitick.ios, com.qualitick.web")
    @patch("accounts.services.social_auth_service.requests.get")
    def test_apple_id_token_signature_and_claims_are_verified(self, mock_get):
        response = Mock()
        response.json.return_value = {"keys": [self.apple_key]}
        mock_get.return_value = response

        with patch(
            "accounts.services.social_auth_service._apple_jwks",
            {"expires_at": 0, "keys": []},
        ):
            email = verify_social_identity(
                "apple", self._apple_token(), "APPLE@example.com"
            )

        self.assertEqual(email, "apple@example.com")
        mock_get.assert_called_once()
        self.assertEqual(mock_get.call_args.args[0], "https://appleid.apple.com/auth/keys")

    @override_settings(APPLE_SIGN_IN_CLIENT_IDS="com.qualitick.web")
    @patch("accounts.services.social_auth_service.requests.get")
    def test_apple_rejects_wrong_audience_and_unverified_email(self, mock_get):
        response = Mock()
        response.json.return_value = {"keys": [self.apple_key]}
        mock_get.return_value = response

        for token in (
            self._apple_token(aud="com.attacker.app"),
            self._apple_token(email_verified=False),
            self._apple_token(exp=time.time() - 1),
        ):
            with self.subTest(token=token):
                with patch(
                    "accounts.services.social_auth_service._apple_jwks",
                    {"expires_at": 0, "keys": []},
                ), self.assertRaises(SocialAuthVerificationError):
                    verify_social_identity("apple", token, "apple@example.com")

    @override_settings(APPLE_SIGN_IN_CLIENT_IDS="com.qualitick.web")
    @patch("accounts.services.social_auth_service.requests.get")
    def test_apple_rejects_tampered_signature(self, mock_get):
        response = Mock()
        response.json.return_value = {"keys": [self.apple_key]}
        mock_get.return_value = response
        token = self._apple_token()
        token = token[:-1] + ("A" if token[-1] != "A" else "B")

        with patch(
            "accounts.services.social_auth_service._apple_jwks",
            {"expires_at": 0, "keys": []},
        ), self.assertRaises(SocialAuthVerificationError):
            verify_social_identity("apple", token, "apple@example.com")

    @override_settings(GOOGLE_SIGN_IN_WEB_CLIENT_ID="google-client-id")
    @patch("accounts.services.social_auth_service.id_token.verify_oauth2_token")
    def test_email_in_request_must_match_verified_provider_email(self, mock_verify):
        mock_verify.return_value = {
            "email": "verified@example.com",
            "email_verified": True,
        }

        with self.assertRaises(SocialAuthVerificationError):
            verify_social_identity("google", "valid-token", "attacker@example.com")

    def test_unsupported_provider_is_rejected(self):
        with self.assertRaises(SocialAuthVerificationError):
            verify_social_identity("mystery", "token", "user@example.com")