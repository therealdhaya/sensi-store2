import json
import time
import urllib.error
import urllib.parse
import urllib.request


class GoogleAuthError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def normalize_customer_email(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("A valid checkout email is required")
    email = value.strip().lower()
    local, separator, domain = email.partition("@")
    if (
        not separator
        or not local
        or "." not in domain
        or any(character.isspace() for character in email)
        or len(email) > 255
    ):
        raise ValueError("A valid checkout email is required")
    return email


def verify_google_id_token(id_token: str, client_id: str) -> dict:
    if not client_id:
        raise GoogleAuthError(503, "Google sign-in is not configured")
    if not id_token:
        raise GoogleAuthError(401, "Google ID token is required")

    url = "https://oauth2.googleapis.com/tokeninfo?" + urllib.parse.urlencode(
        {"id_token": id_token}
    )
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            claims = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        status_code = 401 if error.code in (400, 401) else 503
        detail = (
            "Google sign-in token is invalid"
            if status_code == 401
            else "Google sign-in is temporarily unavailable"
        )
        raise GoogleAuthError(status_code, detail) from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise GoogleAuthError(
            503, "Google sign-in is temporarily unavailable"
        ) from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise GoogleAuthError(
            503, "Google returned an invalid token response"
        ) from error

    if not isinstance(claims, dict):
        raise GoogleAuthError(503, "Google returned an invalid token response")

    try:
        token_expiry = int(claims.get("exp", "0"))
    except (TypeError, ValueError):
        token_expiry = 0

    if (
        claims.get("aud") != client_id
        or claims.get("iss") not in (
            "accounts.google.com",
            "https://accounts.google.com",
        )
        or claims.get("email_verified") not in (True, "true")
        or not claims.get("sub")
        or not claims.get("email")
        or token_expiry <= int(time.time())
    ):
        raise GoogleAuthError(401, "Google sign-in token is invalid")

    return {
        "google_sub": claims["sub"],
        "email": claims["email"],
        "name": claims.get("name") or claims["email"],
        "picture": claims.get("picture"),
    }


def google_user_from_authorization_header(
    authorization: str, client_id: str
) -> dict:
    return google_user_from_session(authorization, "", client_id)


def google_user_from_session(
    authorization: str, session_token: str, client_id: str
) -> dict:
    if session_token.strip():
        return verify_google_id_token(session_token.strip(), client_id)
    scheme, separator, id_token = authorization.partition(" ")
    if not separator or scheme.lower() != "bearer" or not id_token.strip():
        raise GoogleAuthError(401, "Google sign-in is required")
    return verify_google_id_token(id_token.strip(), client_id)
