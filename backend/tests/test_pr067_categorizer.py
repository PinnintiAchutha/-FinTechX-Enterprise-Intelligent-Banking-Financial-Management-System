"""Tests for local merchant expense auto-categorizer (PR 067)."""
from apps.finance.models import ExpenseCategory
from apps.ml_engine.categorizer import classify_merchant_category


def test_classify_merchant_category():
    assert classify_merchant_category("Whole Foods Market") == ExpenseCategory.GROCERIES
    assert classify_merchant_category("Blue Bottle Coffee") == ExpenseCategory.DINING
    assert classify_merchant_category("Metro Fiber Internet") == ExpenseCategory.UTILITIES
    assert classify_merchant_category("Delta Airlines") == ExpenseCategory.TRAVEL
    assert classify_merchant_category("Misc Vendor 123") == ExpenseCategory.OTHER
