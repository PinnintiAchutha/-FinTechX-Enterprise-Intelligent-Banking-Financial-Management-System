"""CSV export and formula-injection sanitization utilities."""
import csv
import io
from collections.abc import Iterable

DANGEROUS_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_csv_cell(value: object) -> str:
    """Neutralize spreadsheet formula injection characters by prefixing an apostrophe."""
    text = "" if value is None else str(value)
    if text.startswith(DANGEROUS_PREFIXES):
        return f"'{text}"
    return text


def render_safe_csv(headers: list[str], rows: Iterable[list[object]]) -> str:
    """Render sanitized CSV string safely."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([sanitize_csv_cell(h) for h in headers])
    for row in rows:
        writer.writerow([sanitize_csv_cell(col) for col in row])
    return buf.getvalue()
