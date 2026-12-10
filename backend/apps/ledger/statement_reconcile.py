"""Running-balance reconciliation verifier across an account's Transaction history."""
from apps.banking.models import BankAccount
from apps.common.money import ZERO, to_decimal
from apps.transfers.models import Transaction, TransactionStatus, TransactionType

CREDIT_TX_TYPES = {
    TransactionType.DEPOSIT,
    TransactionType.TRANSFER_IN,
    TransactionType.LOAN_DISBURSEMENT,
    TransactionType.REFUND,
    TransactionType.INTEREST,
}


def verify_account_running_balances(account: BankAccount) -> dict:
    """Replay completed transactions and verify cumulative balance consistency."""
    account.refresh_from_db(fields=["balance"])
    txs = list(
        Transaction.objects.filter(
            account=account, status=TransactionStatus.COMPLETED
        ).order_by("created_at")
    )
    running = ZERO
    mismatches = []

    # Group by identical timestamp to handle coarse OS clock ticks deterministically
    idx = 0
    while idx < len(txs):
        ts = txs[idx].created_at
        same_tick = []
        while idx < len(txs) and txs[idx].created_at == ts:
            same_tick.append(txs[idx])
            idx += 1

        if len(same_tick) == 1:
            tx = same_tick[0]
            delta = tx.amount if tx.transaction_type in CREDIT_TX_TYPES else -tx.amount
            running = to_decimal(running + delta)
            if running != to_decimal(tx.balance_after):
                mismatches.append(tx.reference)
        else:
            remaining = list(same_tick)
            while remaining:
                matched_idx = None
                for j, cand in enumerate(remaining):
                    delta = cand.amount if cand.transaction_type in CREDIT_TX_TYPES else -cand.amount
                    if to_decimal(running + delta) == to_decimal(cand.balance_after):
                        running = to_decimal(running + delta)
                        matched_idx = j
                        break
                if matched_idx is None:
                    mismatches.extend(c.reference for c in remaining)
                    for c in remaining:
                        delta = c.amount if c.transaction_type in CREDIT_TX_TYPES else -c.amount
                        running = to_decimal(running + delta)
                    break
                remaining.pop(matched_idx)

    return {
        "account_number": account.account_number,
        "computed_balance": running,
        "stored_balance": to_decimal(account.balance),
        "is_consistent": running == to_decimal(account.balance) and len(mismatches) == 0,
        "mismatched_references": mismatches,
    }
