"""JWT claim verification and payload extraction helpers."""
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken

from apps.common.exceptions import ValidationDomainError


def decode_and_validate_access_token(raw_token: str) -> dict:
    """Decode an access JWT and verify required FinTechX claims exist."""
    try:
        token = AccessToken(raw_token)
    except TokenError as exc:
        raise ValidationDomainError(f"Invalid or expired access token: {exc}")
    payload = dict(token.payload)
    for required in ("user_id", "jti", "exp"):
        if required not in payload:
            raise ValidationDomainError(f"JWT missing required claim '{required}'.")
    return payload
