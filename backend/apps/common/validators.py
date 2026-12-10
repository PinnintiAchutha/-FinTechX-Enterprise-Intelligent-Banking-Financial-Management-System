"""Reusable domain validators for banking identifiers, phone numbers, and PINs."""
import re

from apps.common.exceptions import ValidationDomainError

ROUTING_RE = re.compile(r"^[A-Z0-9]{6,20}$")
IBAN_RE = re.compile(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$")
PHONE_E164_RE = re.compile(r"^\+?[1-9]\d{6,14}$")


def validate_ifsc_or_routing(code: str) -> str:
    """Validate and normalize an alphanumeric routing or IFSC code."""
    normalized = (code or "").strip().upper()
    if not ROUTING_RE.match(normalized):
        raise ValidationDomainError(
            "Routing/IFSC code must be 6-20 uppercase alphanumeric characters."
        )
    return normalized


def validate_iban_format(iban: str) -> str:
    """Validate basic IBAN structure and perform MOD-97 checksum check."""
    cleaned = re.sub(r"\s+", "", (iban or "")).upper()
    if not IBAN_RE.match(cleaned):
        raise ValidationDomainError("Invalid IBAN format.")
    rearranged = cleaned[4:] + cleaned[:4]
    numeric = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in rearranged)
    if int(numeric) % 97 != 1:
        raise ValidationDomainError("IBAN failed MOD-97 checksum validation.")
    return cleaned


def validate_phone_e164(phone: str) -> str:
    """Validate normalized international phone number."""
    cleaned = re.sub(r"[\s\-()]", "", (phone or ""))
    if not PHONE_E164_RE.match(cleaned):
        raise ValidationDomainError("Phone number must be 7-15 digits in E.164 format.")
    return cleaned if cleaned.startswith("+") else f"+{cleaned}"


def validate_card_pin_strength(pin: str) -> str:
    """Ensure a 4-digit card PIN is not trivially repeated or sequential."""
    if len(pin) != 4 or not pin.isdigit():
        raise ValidationDomainError("Card PIN must be exactly 4 digits.")
    if len(set(pin)) == 1:
        raise ValidationDomainError("Card PIN cannot consist of identical digits.")
    if pin in {"0123", "1234", "2345", "3456", "4567", "5678", "6789", "9876", "8765", "7654", "4321"}:
        raise ValidationDomainError("Card PIN cannot be a simple sequential pattern.")
    return pin
