"""Structured JSON error views and canonical API error code registry."""
from enum import StrEnum

from django.http import JsonResponse


class ErrorCode(StrEnum):
    VALIDATION_ERROR = "validation_error"
    INSUFFICIENT_FUNDS = "insufficient_funds"
    ACCOUNT_FROZEN = "account_frozen"
    DUPLICATE_IDEMPOTENCY = "duplicate_idempotency"
    FRAUD_BLOCKED = "fraud_blocked"
    LEDGER_IMBALANCE = "ledger_imbalance"
    NOT_FOUND = "resource_not_found"
    INTERNAL_ERROR = "internal_server_error"


def json_404_handler(request, exception=None):
    """Return consistent JSON 404 envelope for unmatched routes."""
    return JsonResponse(
        {
            "error": {
                "code": ErrorCode.NOT_FOUND,
                "status_code": 404,
                "detail": f"Endpoint '{request.path}' was not found.",
            }
        },
        status=404,
    )


def json_500_handler(request):
    """Return safe JSON 500 envelope without leaking stack traces."""
    return JsonResponse(
        {
            "error": {
                "code": ErrorCode.INTERNAL_ERROR,
                "status_code": 500,
                "detail": "An unexpected internal error occurred.",
            }
        },
        status=500,
    )
