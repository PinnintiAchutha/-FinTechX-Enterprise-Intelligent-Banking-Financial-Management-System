"""SQL loan portfolio summary and delinquency metrics."""
from django.db.models import DecimalField, Sum, Value
from django.db.models.functions import Coalesce

from apps.common.money import ZERO, to_decimal
from apps.loans.models import EMISchedule, EMIStatus, Loan, LoanStatus


def get_loan_portfolio_summary() -> dict:
    """Compute active loan book, paid-off count, and overdue EMI metrics in SQL."""
    dec_zero = Value(ZERO, output_field=DecimalField(max_digits=14, decimal_places=2))
    active_qs = Loan.objects.filter(status=LoanStatus.ACTIVE)
    outstanding = active_qs.aggregate(total=Coalesce(Sum("outstanding_principal"), dec_zero))["total"]
    overdue_count = EMISchedule.objects.filter(status=EMIStatus.OVERDUE).count()
    return {
        "active_loans_count": active_qs.count(),
        "paid_off_loans_count": Loan.objects.filter(status=LoanStatus.PAID_OFF).count(),
        "total_outstanding_principal": to_decimal(outstanding),
        "overdue_installments_count": overdue_count,
    }
