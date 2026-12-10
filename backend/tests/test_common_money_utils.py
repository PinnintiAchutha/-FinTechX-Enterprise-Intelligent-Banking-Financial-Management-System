"""Tests for monetary precision, minor units, references, and masking helpers."""
from decimal import Decimal

import pytest
from apps.common.exceptions import ValidationDomainError
from apps.common.money import ensure_positive_amount, from_minor_units, to_decimal, to_minor_units
from apps.common.utils import generate_reference, mask_identifier


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("10", Decimal("10.00")),
        ("10.125", Decimal("10.13")),
        ("10.124", Decimal("10.12")),
        (99.9, Decimal("99.90")),
        (0, Decimal("0.00")),
        (Decimal("1234.567"), Decimal("1234.57")),
        ("0.005", Decimal("0.01")),
        ("-45.25", Decimal("-45.25")),
    ],
)
def test_to_decimal_precision(raw, expected):
    assert to_decimal(raw) == expected


@pytest.mark.parametrize("bad_amount", ["0", "0.00", "-0.01", "-100", -5])
def test_ensure_positive_amount_rejects_non_positive(bad_amount):
    with pytest.raises(ValidationDomainError):
        ensure_positive_amount(bad_amount)


@pytest.mark.parametrize("good_amount", ["0.01", "1", "250.50", Decimal("99999.99")])
def test_ensure_positive_amount_accepts_positive(good_amount):
    assert ensure_positive_amount(good_amount) > Decimal("0.00")


@pytest.mark.parametrize(
    "dollars,cents",
    [("0.00", 0), ("0.01", 1), ("12.34", 1234), ("1000.00", 100000), ("999.99", 99999)],
)
def test_minor_units_roundtrip(dollars, cents):
    assert to_minor_units(dollars) == cents
    assert from_minor_units(cents) == Decimal(dollars)


@pytest.mark.parametrize("prefix", ["DEP", "WDR", "TRF", "JRN", "LON", "CRD", "PAY", "RFD"])
def test_generate_reference_format(prefix):
    ref = generate_reference(prefix, 8)
    assert ref.startswith(f"{prefix}-")
    assert len(ref) == len(prefix) + 1 + 8


@pytest.mark.parametrize(
    "raw,visible,expected",
    [
        ("", 4, ""),
        ("1234", 4, "****"),
        ("12345678", 4, "****5678"),
        ("US9823412", 4, "*****3412"),
    ],
)
def test_mask_identifier(raw, visible, expected):
    assert mask_identifier(raw, visible) == expected
