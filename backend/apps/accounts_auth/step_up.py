"""Step-up MFA enforcement policy for sensitive high-risk banking actions."""
from decimal import Decimal

from apps.common.money import to_decimal

STEP_UP_TRANSFER_THRESHOLD = Decimal("5000.00")


def requires_step_up_mfa(*, action: str, amount: Decimal | str | None = None, user_mfa_enabled: bool = False) -> bool:
    """Determine whether an operation requires step-up OTP verification."""
    sensitive_actions = {"CHANGE_PIN", "ADD_BENEFICIARY", "CLOSE_ACCOUNT", "DISABLE_MFA"}
    if action.upper() in sensitive_actions:
        return True
    if action.upper() == "TRANSFER" and amount is not None:
        return to_decimal(amount) >= STEP_UP_TRANSFER_THRESHOLD
    return user_mfa_enabled
