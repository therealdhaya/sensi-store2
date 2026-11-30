import json
import time
import unittest
from unittest.mock import patch

from backend.app import auth


class FakeGoogleResponse:
    def __init__(self, claims):
        self.claims = claims

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self):
        return json.dumps(self.claims).encode("utf-8")


def verified_claims(**overrides):
    claims = {
        "aud": "test-client",
        "iss": "https://accounts.google.com",
        "email_verified": "true",
        "sub": "google-user-123",
        "email": "player@example.com",
        "name": "Player",
        "exp": str(int(time.time()) + 300),
    }
    claims.update(overrides)
    return claims


class GoogleAuthTests(unittest.TestCase):
    def test_google_id_token_returns_verified_profile(self):
        with patch.object(
            auth.urllib.request,
            "urlopen",
            return_value=FakeGoogleResponse(verified_claims()),
        ):
            profile = auth.verify_google_id_token("id-token", "test-client")

        self.assertEqual(profile["email"], "player@example.com")
        self.assertEqual(profile["google_sub"], "google-user-123")

    def test_google_id_token_rejects_unverified_claims(self):
        cases = (
            verified_claims(aud="different-client"),
            verified_claims(email_verified="false"),
            verified_claims(exp=str(int(time.time()) - 1)),
        )
        for claims in cases:
            with self.subTest(claims=claims), patch.object(
                auth.urllib.request,
                "urlopen",
                return_value=FakeGoogleResponse(claims),
            ):
                with self.assertRaises(auth.GoogleAuthError) as error:
                    auth.verify_google_id_token("id-token", "test-client")
                self.assertEqual(error.exception.status_code, 401)

    def test_account_requests_require_bearer_token(self):
        with self.assertRaises(auth.GoogleAuthError) as error:
            auth.google_user_from_authorization_header("", "test-client")

        self.assertEqual(error.exception.status_code, 401)

    def test_account_request_prefers_fresh_bearer_over_session_cookie(self):
        profile = {"email": "player@example.com"}
        with patch.object(auth, "verify_google_id_token", return_value=profile) as verify:
            result = auth.google_user_from_session(
                "Bearer fresh-token",
                "stale-cookie-token",
                "test-client",
            )

        self.assertEqual(result, profile)
        verify.assert_called_once_with("fresh-token", "test-client")

    def test_checkout_email_is_normalized_and_validated(self):
        self.assertEqual(
            auth.normalize_customer_email("  Player@Example.com "),
            "player@example.com",
        )
        with self.assertRaises(ValueError):
            auth.normalize_customer_email("invalid-email")


if __name__ == "__main__":
    unittest.main()
