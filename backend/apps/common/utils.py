"""Shared reference generators and masking utilities."""
import secrets
import string


def generate_reference(prefix: str, length: int = 10) -> str:
    """Generate a deterministic-prefix random alphanumeric banking reference."""
    alphabet = string.ascii_uppercase + string.digits
    token = "".join(secrets.choice(alphabet) for _ in range(length))
    return f"{prefix}-{token}"


def mask_identifier(value: str, visible_tail: int = 4) -> str:
    """Mask sensitive identifiers such as account numbers or national IDs."""
    if not value:
        return ""
    if len(value) <= visible_tail:
        return "*" * len(value)
    return ("*" * (len(value) - visible_tail)) + value[-visible_tail:]
