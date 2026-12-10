"""Prefetched Customer 360 snapshot query helper."""
from apps.customers.models import Customer


def get_customer_360_snapshot(*, customer_id: str) -> dict:
    """Fetch customer, branch, accounts, cards, and loans with minimal DB roundtrips."""
    customer = (
        Customer.objects.select_related("user", "branch")
        .prefetch_related("accounts", "cards", "loans")
        .get(pk=customer_id)
    )
    return {
        "customer_number": customer.customer_number,
        "full_name": customer.user.full_name,
        "kyc_status": customer.kyc_status,
        "branch_code": customer.branch.code if customer.branch else None,
        "accounts_count": customer.accounts.count(),
        "cards_count": customer.cards.count(),
        "loans_count": customer.loans.count(),
    }
