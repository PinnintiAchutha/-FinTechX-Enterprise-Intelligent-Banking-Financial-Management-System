"""Safe CSV exporter for account transaction history."""
from apps.banking.models import BankAccount
from apps.common.export_utils import render_safe_csv
from apps.transfers.models import Transaction


def export_account_transactions_csv(account: BankAccount) -> str:
    """Export an account's transactions with CSV formula-injection neutralization."""
    txs = Transaction.objects.filter(account=account).order_by("-created_at")
    headers = ["Reference", "Type", "Amount", "Balance After", "Status", "Description", "Timestamp"]
    rows = [
        [
            tx.reference,
            tx.transaction_type,
            str(tx.amount),
            str(tx.balance_after),
            tx.status,
            tx.description,
            tx.created_at.isoformat(),
        ]
        for tx in txs
    ]
    return render_safe_csv(headers, rows)
