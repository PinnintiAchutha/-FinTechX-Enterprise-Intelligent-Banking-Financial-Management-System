"""Domain exceptions and uniform DRF exception handler for FinTechX."""
from typing import Any

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler


class FinTechXError(APIException):
    """Base domain exception producing structured error responses."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "A banking domain error occurred."
    default_code = "fintechx_error"


class ValidationDomainError(FinTechXError):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "validation_error"


class InsufficientFundsError(FinTechXError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "Insufficient available balance for this operation."
    default_code = "insufficient_funds"


class AccountFrozenError(FinTechXError):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Account is frozen or closed and cannot process transactions."
    default_code = "account_frozen"


class DuplicateIdempotencyError(FinTechXError):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Duplicate request detected for this idempotency key."
    default_code = "duplicate_idempotency"


class FraudBlockedError(FinTechXError):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Transaction blocked by real-time fraud risk controls."
    default_code = "fraud_blocked"


class LedgerImbalanceError(FinTechXError):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = "Double-entry ledger invariant violation: debits do not equal credits."
    default_code = "ledger_imbalance"


def fintechx_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    """Return consistent JSON error payloads across all FinTechX APIs."""
    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        return Response(
            {"error": {"code": "validation_error", "detail": detail}},
            status=status.HTTP_400_BAD_REQUEST,
        )

    response = exception_handler(exc, context)
    if response is None:
        return None

    code = getattr(exc, "default_code", "api_error")
    if hasattr(exc, "get_codes"):
        codes = exc.get_codes()
        if isinstance(codes, str):
            code = codes

    response.data = {
        "error": {
            "code": code,
            "status_code": response.status_code,
            "detail": response.data,
        }
    }
    return response
