"""Route-level tests for Facebook and Apple social authentication."""
from unittest.mock import patch

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.repositories import UserRepository
from backend.utils import get_db_alias


class SocialAuthProviderViewsTest(TestCase):
    """Ensure the social endpoints pass provider-specific tokens to verification."""

    def setUp(self):
        self.client = APIClient()
        self.sign_in_url = "/accounts/sign-in-third-party/"
        self.sign_up_url = "/accounts/sign-up-third-party/"
        self.email = "provider-user@example.com"
        UserRepository.create_user(
            username="provideruser",
            email=self.email,
            password="password123",
            is_active=True,
            current_language="en",
            db_alias=get_db_alias(),
        )

    def test_facebook_sign_in_uses_access_token_and_verified_identity(self):
        with patch(
            "accounts.views.sign_in_views.verify_social_identity",
            return_value=self.email,
        ) as verify:
            response = self.client.post(self.sign_in_url, {
                "email": self.email,
                "access_token": "facebook-user-token",
                "type_third_party": "facebook",
                "selected_language": "en",
            })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        verify.assert_called_once_with("facebook", "facebook-user-token", self.email)

    def test_apple_sign_in_uses_id_token_and_verified_identity(self):
        with patch(
            "accounts.views.sign_in_views.verify_social_identity",
            return_value=self.email,
        ) as verify:
            response = self.client.post(self.sign_in_url, {
                "email": self.email,
                "id_token": "apple-identity-token",
                "type_third_party": "apple",
                "selected_language": "en",
            })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        verify.assert_called_once_with("apple", "apple-identity-token", self.email)

    def test_facebook_sign_up_uses_access_token_and_creates_verified_account(self):
        email = "new-facebook@example.com"
        with patch(
            "accounts.views.sign_up_views.verify_social_identity",
            return_value=email,
        ) as verify:
            response = self.client.post(self.sign_up_url, {
                "email": email,
                "access_token": "facebook-user-token",
                "type_third_party": "facebook",
                "first_name": "Facebook",
                "last_name": "User",
                "selected_language": "en",
            })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["is_new_user"])
        self.assertTrue(UserRepository.get_by_email(email, db_alias=get_db_alias())
                        .is_user_email_validated)
        verify.assert_called_once_with("facebook", "facebook-user-token", email)

    def test_apple_sign_up_uses_id_token_and_creates_verified_account(self):
        email = "new-apple@example.com"
        with patch(
            "accounts.views.sign_up_views.verify_social_identity",
            return_value=email,
        ) as verify:
            response = self.client.post(self.sign_up_url, {
                "email": email,
                "id_token": "apple-identity-token",
                "type_third_party": "apple",
                "first_name": "Apple",
                "last_name": "User",
                "selected_language": "en",
            })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["is_new_user"])
        self.assertTrue(UserRepository.get_by_email(email, db_alias=get_db_alias())
                        .is_user_email_validated)
        verify.assert_called_once_with("apple", "apple-identity-token", email)

    def test_facebook_sign_in_requires_access_token(self):
        response = self.client.post(self.sign_in_url, {
            "email": self.email,
            "id_token": "not-a-facebook-access-token",
            "type_third_party": "facebook",
            "selected_language": "en",
        })

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)