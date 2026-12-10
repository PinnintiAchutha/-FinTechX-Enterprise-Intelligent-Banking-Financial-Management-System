"""Aggregation services producing role-specific dashboards for 5 banking personas."""
from datetime import timedelta

from django.db.models import Avg, Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.accounts_auth.models import User, UserRole
from apps.banking.models import AccountStatus, BankAccount
from apps.cards.models import Card
from apps.common.money import ZERO, to_decimal
from apps.customers.models import Customer, KYCStatus
from apps.customers.services import CustomerService
from apps.finance.models import Expense
from apps.ledger.models import LedgerAccount, ReconciliationRecord
from apps.loans.models import Loan, LoanApplication, LoanApplicationStatus, LoanStatus
from apps.operations.models import AuditLog, Notification, SupportTicket, TicketStatus
from apps.organization.models import Branch, Employee
from apps.payments.models import PaymentGatewayTransaction
from apps.risk_fraud.models import AlertStatus, CreditScoreRecord, FraudAlert


class AnalyticsService:
    """Computes live metrics for Customer, Employee, Branch Manager, Risk Analyst, and Admin."""

    @staticmethod
    def customer_dashboard(user: User) -> dict:
        from apps.transfers.models import Transaction

        customer = CustomerService.ensure_profile_for_user(user=user)
        accounts = BankAccount.objects.filter(customer=customer)
        total_balance = accounts.aggregate(total=Sum("balance"))["total"] or ZERO
        active_loans = Loan.objects.filter(customer=customer, status=LoanStatus.ACTIVE)
        total_loan_outstanding = (
            active_loans.aggregate(total=Sum("outstanding_principal"))["total"] or ZERO
        )
        cards_count = Card.objects.filter(customer=customer).count()
        unread_notifications = Notification.objects.filter(user=user, is_read=False).count()

        since = timezone.now() - timedelta(days=30)
        txs = Transaction.objects.filter(account__customer=customer, created_at__gte=since)
        daily_flow = list(
            txs.annotate(day=TruncDate("created_at"))
            .values("day", "transaction_type")
            .annotate(total=Sum("amount"))
            .order_by("day")
        )
        spend_by_category = [
            {"category": r["category"], "total": float(r["total"])}
            for r in Expense.objects.filter(customer=customer)
            .values("category")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        ]
        latest_credit = CreditScoreRecord.objects.filter(customer=customer).first()

        return {
            "role": UserRole.CUSTOMER,
            "customer_number": customer.customer_number,
            "kyc_status": customer.kyc_status,
            "segment_label": customer.segment_label,
            "total_balance": str(to_decimal(total_balance)),
            "accounts_count": accounts.count(),
            "active_loans_count": active_loans.count(),
            "loan_outstanding": str(to_decimal(total_loan_outstanding)),
            "cards_count": cards_count,
            "unread_notifications": unread_notifications,
            "credit_score": latest_credit.score if latest_credit else None,
            "credit_band": latest_credit.credit_band if latest_credit else None,
            "daily_flow": [
                {
                    "date": str(item["day"]),
                    "type": item["transaction_type"],
                    "amount": float(item["total"]),
                }
                for item in daily_flow
            ],
            "spend_by_category": spend_by_category,
        }

    @staticmethod
    def employee_dashboard() -> dict:
        from apps.transfers.models import Transaction

        pending_kyc = Customer.objects.filter(
            kyc_status__in=[KYCStatus.PENDING, KYCStatus.UNDER_REVIEW]
        ).count()
        pending_loans = LoanApplication.objects.filter(
            status=LoanApplicationStatus.PENDING
        ).count()
        open_tickets = SupportTicket.objects.filter(
            status__in=[TicketStatus.OPEN, TicketStatus.IN_PROGRESS]
        ).count()
        today_tx_count = Transaction.objects.filter(
            created_at__date=timezone.now().date()
        ).count()
        return {
            "role": UserRole.EMPLOYEE,
            "pending_kyc_count": pending_kyc,
            "pending_loan_applications": pending_loans,
            "open_support_tickets": open_tickets,
            "today_transactions_count": today_tx_count,
            "total_customers": Customer.objects.count(),
            "active_accounts": BankAccount.objects.filter(status=AccountStatus.ACTIVE).count(),
        }

    @staticmethod
    def branch_manager_dashboard() -> dict:
        branches = Branch.objects.annotate(
            customers_total=Count("customers", distinct=True),
            employees_total=Count("employees", distinct=True),
            deposits_total=Sum("accounts__balance"),
        )
        branch_rows = [
            {
                "id": str(b.id),
                "code": b.code,
                "name": b.name,
                "city": b.city,
                "customers_count": b.customers_total,
                "employees_count": b.employees_total,
                "total_deposits": float(b.deposits_total or ZERO),
                "monthly_target": float(b.monthly_target_volume),
            }
            for b in branches
        ]
        return {
            "role": UserRole.BRANCH_MANAGER,
            "total_branches": len(branch_rows),
            "total_employees": Employee.objects.filter(is_active=True).count(),
            "total_deposits_managed": str(
                to_decimal(BankAccount.objects.aggregate(total=Sum("balance"))["total"] or ZERO)
            ),
            "branches": branch_rows,
        }

    @staticmethod
    def risk_analyst_dashboard() -> dict:
        from apps.transfers.models import Transaction

        open_alerts = FraudAlert.objects.filter(status=AlertStatus.OPEN).count()
        confirmed_fraud = FraudAlert.objects.filter(status=AlertStatus.CONFIRMED_FRAUD).count()
        flagged_txs = Transaction.objects.filter(is_flagged=True).count()
        avg_credit = CreditScoreRecord.objects.aggregate(avg=Avg("score"))["avg"] or 0
        risk_distribution = [
            {"tier": r["risk_tier"], "count": r["count"]}
            for r in Customer.objects.values("risk_tier").annotate(count=Count("id"))
        ]
        severity_breakdown = [
            {"severity": r["severity"], "count": r["count"]}
            for r in FraudAlert.objects.values("severity").annotate(count=Count("id"))
        ]
        return {
            "role": UserRole.RISK_ANALYST,
            "open_fraud_alerts": open_alerts,
            "confirmed_fraud_cases": confirmed_fraud,
            "flagged_transactions_count": flagged_txs,
            "average_credit_score": round(float(avg_credit), 1),
            "risk_tier_distribution": risk_distribution,
            "alert_severity_breakdown": severity_breakdown,
        }

    @staticmethod
    def admin_dashboard() -> dict:
        from apps.transfers.models import Transaction

        total_deposits = BankAccount.objects.aggregate(total=Sum("balance"))["total"] or ZERO
        total_loan_book = (
            Loan.objects.filter(status=LoanStatus.ACTIVE).aggregate(
                total=Sum("outstanding_principal")
            )["total"]
            or ZERO
        )
        total_tx_volume = Transaction.objects.aggregate(total=Sum("amount"))["total"] or ZERO
        latest_rec = ReconciliationRecord.objects.first()
        ledger_accounts = [
            {"code": acc.code, "name": acc.name, "category": acc.category, "balance": float(acc.balance)}
            for acc in LedgerAccount.objects.all()
        ]
        role_counts = [
            {"role": r["role"], "count": r["count"]}
            for r in User.objects.values("role").annotate(count=Count("id"))
        ]
        return {
            "role": UserRole.ADMIN,
            "total_users": User.objects.count(),
            "total_customers": Customer.objects.count(),
            "total_accounts": BankAccount.objects.count(),
            "total_deposits": str(to_decimal(total_deposits)),
            "total_loan_book": str(to_decimal(total_loan_book)),
            "total_transaction_volume": str(to_decimal(total_tx_volume)),
            "total_payments_processed": PaymentGatewayTransaction.objects.count(),
            "open_fraud_alerts": FraudAlert.objects.filter(status=AlertStatus.OPEN).count(),
            "audit_logs_count": AuditLog.objects.count(),
            "latest_reconciliation_status": latest_rec.status if latest_rec else "NOT_RUN",
            "ledger_accounts": ledger_accounts,
            "users_by_role": role_counts,
        }
