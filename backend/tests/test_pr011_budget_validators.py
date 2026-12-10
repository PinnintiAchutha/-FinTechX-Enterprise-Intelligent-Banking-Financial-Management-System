"""Tests for budget parameter validation (PR 011)."""
from decimal import Decimal

import pytest
from apps.common.exceptions import ValidationDomainError
from apps.finance.validators import validate_budget_parameters


def test_budget_parameter_validation():
    m, y, lim, pct = validate_budget_parameters(
        month=12, year=2026, limit_amount="500.00", alert_threshold_percent=80
    )
    assert (m, y, lim, pct) == (12, 2026, Decimal("500.00"), 80)

    for kwargs in [
        {"month": 13, "year": 2026, "limit_amount": "100", "alert_threshold_percent": 80},
        {"month": 5, "year": 1999, "limit_amount": "100", "alert_threshold_percent": 80},
        {"month": 5, "year": 2026, "limit_amount": "0", "alert_threshold_percent": 80},
        {"month": 5, "year": 2026, "limit_amount": "100", "alert_threshold_percent": 5},
    ]:
        with pytest.raises(ValidationDomainError):
            validate_budget_parameters(**kwargs)
