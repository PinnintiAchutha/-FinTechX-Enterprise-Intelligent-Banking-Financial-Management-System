"""Transfer channel caps and memo sanitization policies."""
import re
from decimal import Decimal

from apps.common.exceptions import ValidationDomainError
from apps.common.money import to_decimal

CHANNEL_SINGLE_TX_CAPS = {
    "MOBILE": Decimal("25000.00"),
    "WEB": Decimal("100000.00"),
    "API": Decimal("250000.00"),
    "SCHEDULED": Decimal("50000.00"),
}

CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f<>]")


def sanitize_transfer_description(text: str, max_length: int = 200) -> str:
    """Strip unsafe HTML/control characters from transfer memos."""
    cleaned = CONTROL_CHARS_RE.sub("", (text or "").strip())
    return cleaned[:max_length] or "Money Transfer"


def enforce_channel_single_transfer_cap(amount: Decimal, channel: str) -> None:
    """Enforce per-channel single-transfer ceiling."""
    cap = CHANNEL_SINGLE_TX_CAPS.get(channel.upper())
    if cap is None:
        raise ValidationDomainError(f"Unsupported transfer channel: {channel}")
    if to_decimal(amount) > cap:
        raise ValidationDomainError(
            f"Amount ${to_decimal(amount)} exceeds {channel} single-transfer cap of ${cap}."
        )
