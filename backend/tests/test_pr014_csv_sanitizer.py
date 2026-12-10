"""Tests for CSV formula injection sanitization and rendering (PR 014)."""
from apps.common.export_utils import render_safe_csv, sanitize_csv_cell


def test_csv_formula_sanitization():
    assert sanitize_csv_cell("=CMD|'/C calc'!A0") == "'=CMD|'/C calc'!A0"
    assert sanitize_csv_cell("+123") == "'+123"
    assert sanitize_csv_cell("-50.00") == "'-50.00"
    assert sanitize_csv_cell("@SUM(A1:A2)") == "'@SUM(A1:A2)"
    assert sanitize_csv_cell("Normal Memo") == "Normal Memo"

    out = render_safe_csv(["Ref", "Memo"], [["TRF-1", "=HYPERLINK()"]])
    assert "'=HYPERLINK()" in out
