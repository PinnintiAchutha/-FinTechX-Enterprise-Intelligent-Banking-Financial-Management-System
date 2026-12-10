"""Services for expense recording, budget utilization alerts, and spending insights."""
from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone

from apps.common.money import ZERO, ensure_positive_amount, to_decimal
from apps.operations.models import NotificationCategory
from apps.operations.services import NotificationService

from .models import Budget, Expense, ExpenseCategory


class ExpenseService:
    """Records customer expenses and checks budget alert thresholds."""

    @staticmethod
    def normalize_category(category: str) -> str:
        upper = (category or "OTHER").strip().upper()
        if upper in ExpenseCategory.values:
            return upper
        return ExpenseCategory.OTHER

    @staticmethod
    def record_expense(
        *,
        customer,
        account=None,
        category: str,
        merchant: str,
        amount: Decimal | str,
        expense_date=None,
        description: str = "",
        transaction_reference: str = "",
    ) -> Expense:
        amt = ensure_positive_amount(amount, "Expense amount")
        dt = expense_date or timezone.now().date()
        cat = ExpenseService.normalize_category(category)

        expense = Expense.objects.create(
            customer=customer,
            account=account,
            category=cat,
            merchant=merchant,
            amount=amt,
            expense_date=dt,
            description=description[:255],
            transaction_reference=transaction_reference,
        )

        budget = Budget.objects.filter(
            customer=customer, category=cat, month=dt.month, year=dt.year
        ).first()
        if budget and budget.limit_amount > ZERO:
            spent = (
                Expense.objects.filter(
                    customer=customer,
                    category=cat,
                    expense_date__month=dt.month,
                    expense_date__year=dt.year,
                ).aggregate(total=Sum("amount"))["total"]
                or ZERO
            )
            pct = (spent / budget.limit_amount) * Decimal("100")
            if pct >= Decimal(budget.alert_threshold_percent):
                NotificationService.notify(
                    user=customer.user,
                    title=f"Budget Alert: {cat}",
                    message=(
                        f"You have spent ${to_decimal(spent)} of your ${budget.limit_amount} "
                        f"{cat} budget ({pct:.1f}%)."
                    ),
                    category=NotificationCategory.BUDGET,
                )
        return expense

    @staticmethod
    def get_budget_summary(*, customer, month: int, year: int) -> list[dict]:
        budgets = Budget.objects.filter(customer=customer, month=month, year=year)
        expenses_by_cat = {
            row["category"]: row["total"]
            for row in Expense.objects.filter(
                customer=customer, expense_date__month=month, expense_date__year=year
            )
            .values("category")
            .annotate(total=Sum("amount"))
        }
        summary = []
        for b in budgets:
            spent = to_decimal(expenses_by_cat.get(b.category, ZERO))
            pct = float((spent / b.limit_amount) * Decimal("100")) if b.limit_amount > ZERO else 0.0
            summary.append(
                {
                    "id": str(b.id),
                    "category": b.category,
                    "limit_amount": str(b.limit_amount),
                    "spent_amount": str(spent),
                    "remaining_amount": str(to_decimal(max(ZERO, b.limit_amount - spent))),
                    "utilization_percent": round(pct, 2),
                    "status": "EXCEEDED"
                    if spent > b.limit_amount
                    else ("WARNING" if pct >= b.alert_threshold_percent else "ON_TRACK"),
                }
            )
        return summary
