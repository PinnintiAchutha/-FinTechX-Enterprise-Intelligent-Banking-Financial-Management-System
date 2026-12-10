"""Services for Fraud Detection, Credit Scoring, Risk Assessment, and Compliance Reporting."""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Avg, Sum
from django.utils import timezone

from apps.banking.models import BankAccount
from apps.common.exceptions import ValidationDomainError
from apps.common.money import ZERO, to_decimal
from apps.common.utils import generate_reference
from apps.customers.models import Customer, KYCStatus, RiskTier
from apps.ml_engine.services import (
    CreditRiskService,
    CustomerSegmentationService,
    FraudMLService,
    PersonalizedBudgetRecommender,
)
from apps.operations.models import NotificationCategory
from apps.operations.services import NotificationService

from .models import (
    AlertSeverity,
    AlertStatus,
    ComplianceReport,
    CreditScoreRecord,
    FraudAlert,
    RiskAssessment,
)


class RiskFraudService:
    """Combines deterministic banking risk rules with local Scikit-learn ML inference."""

    @staticmethod
    def evaluate_transfer(
        *,
        source_account: BankAccount,
        destination_account: BankAccount,
        amount: Decimal,
        channel: str = "WEB",
    ) -> dict:
        from apps.transfers.models import Beneficiary, Transaction

        now = timezone.now()
        last_24h = now - timedelta(hours=24)
        velocity_24h = Transaction.objects.filter(
            account=source_account, created_at__gte=last_24h
        ).count()
        balance_float = max(1.0, float(source_account.balance))
        ratio = min(2.5, float(amount) / balance_float)
        is_new_beneficiary = not Beneficiary.objects.filter(
            customer=source_account.customer,
            account_number=destination_account.account_number,
        ).exists()

        ml_pred = FraudMLService.predict(
            amount=float(amount),
            hour_of_day=now.hour,
            tx_velocity_24h=velocity_24h,
            amount_to_balance_ratio=ratio,
            is_new_beneficiary=is_new_beneficiary,
            channel=channel,
        )

        reasons = []
        rule_boost = 0.0
        if amount >= Decimal("10000.00"):
            reasons.append("High-value transfer >= $10,000 threshold")
            rule_boost += 0.25
        if velocity_24h >= 8:
            reasons.append(f"High 24h velocity ({velocity_24h} transactions)")
            rule_boost += 0.20
        if ratio >= 0.90 and amount >= Decimal("2500.00"):
            reasons.append("Near-total balance drain pattern")
            rule_boost += 0.20
        if ml_pred["is_unusual_anomaly"]:
            reasons.append("IsolationForest unusual transaction anomaly")
            rule_boost += 0.15

        combined_score = min(0.9999, max(ml_pred["fraud_probability"], rule_boost))
        is_flagged = combined_score >= 0.45 or ml_pred["is_unusual_anomaly"]
        action = "BLOCK" if combined_score >= 0.88 else ("FLAG" if is_flagged else "ALLOW")

        if is_flagged:
            severity = (
                AlertSeverity.CRITICAL
                if combined_score >= 0.85
                else (AlertSeverity.HIGH if combined_score >= 0.65 else AlertSeverity.MEDIUM)
            )
            FraudAlert.objects.create(
                alert_reference=generate_reference("FRD", 8),
                customer=source_account.customer,
                account=source_account,
                amount=to_decimal(amount),
                risk_score=Decimal(str(round(combined_score, 4))),
                severity=severity,
                status=AlertStatus.OPEN,
                reasons=reasons or ["Elevated ML fraud probability"],
            )

        return {
            "risk_score": combined_score,
            "ml_fraud_probability": ml_pred["fraud_probability"],
            "is_unusual_anomaly": ml_pred["is_unusual_anomaly"],
            "is_flagged": is_flagged,
            "action": action,
            "reasons": reasons,
        }

    @staticmethod
    def resolve_fraud_alert(
        *, alert: FraudAlert, analyst, status: str, notes: str = ""
    ) -> FraudAlert:
        if status not in AlertStatus.values:
            raise ValidationDomainError("Invalid fraud alert resolution status.")
        alert.status = status
        alert.reviewed_by = analyst
        alert.resolution_notes = notes
        alert.save(update_fields=["status", "reviewed_by", "resolution_notes", "updated_at"])
        if status == AlertStatus.CONFIRMED_FRAUD:
            NotificationService.notify(
                user=alert.customer.user,
                title="Security Alert: Confirmed Unusual Activity",
                message="Our risk team confirmed suspicious activity on your account. Please review your cards and credentials.",
                category=NotificationCategory.SECURITY,
            )
        return alert

    @staticmethod
    def compute_credit_score(customer: Customer) -> CreditScoreRecord:
        from apps.cards.models import Card, CardType
        from apps.loans.models import EMISchedule, EMIStatus, Loan, LoanStatus

        accounts = BankAccount.objects.filter(customer=customer)
        avg_bal = float(accounts.aggregate(avg=Avg("balance"))["avg"] or 1000.0)
        annual_income = float(customer.annual_income or 60000.0)
        monthly_income = max(1.0, annual_income / 12.0)

        active_emis = float(
            Loan.objects.filter(customer=customer, status=LoanStatus.ACTIVE).aggregate(
                total=Sum("emi_amount")
            )["total"]
            or 0.0
        )
        dti = min(0.95, active_emis / monthly_income)

        credit_cards = Card.objects.filter(customer=customer, card_type=CardType.CREDIT)
        total_limit = float(credit_cards.aggregate(total=Sum("credit_limit"))["total"] or 0.0)
        total_used = float(
            credit_cards.aggregate(total=Sum("outstanding_credit_balance"))["total"] or 0.0
        )
        util = min(1.0, total_used / total_limit) if total_limit > 0 else 0.15

        late_count = EMISchedule.objects.filter(
            loan__customer=customer, status=EMIStatus.OVERDUE
        ).count()
        age_months = max(3, int((timezone.now() - customer.created_at).days / 30) + 12)
        kyc_ok = customer.kyc_status == KYCStatus.VERIFIED

        pred = CreditRiskService.predict(
            annual_income=annual_income,
            debt_to_income=dti,
            credit_utilization=util,
            late_payments_12m=late_count,
            account_age_months=age_months,
            avg_balance=avg_bal,
            kyc_verified=kyc_ok,
        )
        return CreditScoreRecord.objects.create(
            customer=customer,
            score=pred["predicted_credit_score"],
            credit_band=pred["credit_band"],
            default_probability=Decimal(str(pred["default_probability"])),
            factors={
                "annual_income": annual_income,
                "debt_to_income": round(dti, 4),
                "credit_utilization": round(util, 4),
                "late_payments_12m": late_count,
                "avg_balance": round(avg_bal, 2),
                "kyc_verified": kyc_ok,
            },
        )

    @staticmethod
    def assess_customer_risk(*, customer: Customer, analyst=None) -> RiskAssessment:
        from apps.finance.models import Expense
        from apps.transfers.models import Transaction

        credit_rec = RiskFraudService.compute_credit_score(customer)
        open_alerts = FraudAlert.objects.filter(
            customer=customer, status__in=[AlertStatus.OPEN, AlertStatus.CONFIRMED_FRAUD]
        ).count()
        tx_count = Transaction.objects.filter(account__customer=customer).count()
        total_spend = float(
            Expense.objects.filter(customer=customer).aggregate(total=Sum("amount"))["total"] or 0.0
        )
        monthly_income = max(1.0, float(customer.annual_income) / 12.0)
        savings_rate = max(0.0, min(0.8, (monthly_income - total_spend) / monthly_income))

        seg = CustomerSegmentationService.segment(
            monthly_spend=total_spend or 1200.0,
            savings_rate=savings_rate,
            tx_frequency=max(4, tx_count),
            discretionary_ratio=0.32,
            digital_channel_share=0.85,
        )

        risk_points = float(credit_rec.default_probability) * 60.0 + open_alerts * 15.0
        if customer.kyc_status != KYCStatus.VERIFIED:
            risk_points += 20.0
        overall = min(100.0, round(risk_points, 2))
        tier = (
            RiskTier.HIGH if overall >= 60.0 else (RiskTier.MEDIUM if overall >= 30.0 else RiskTier.LOW)
        )

        customer.risk_tier = tier
        customer.segment_label = seg["segment_label"]
        customer.save(update_fields=["risk_tier", "segment_label", "updated_at"])

        return RiskAssessment.objects.create(
            customer=customer,
            assessed_by=analyst,
            overall_risk_score=Decimal(str(overall)),
            risk_tier=tier,
            segment_label=seg["segment_label"],
            findings={
                "credit_score": credit_rec.score,
                "credit_band": credit_rec.credit_band,
                "open_fraud_alerts": open_alerts,
                "kyc_status": customer.kyc_status,
                "tx_count": tx_count,
            },
        )

    @staticmethod
    def get_financial_behavior_and_budget_advice(customer: Customer) -> dict:
        from apps.finance.models import Expense

        rows = (
            Expense.objects.filter(customer=customer)
            .values("category")
            .annotate(total=Sum("amount"))
        )
        cat_spend = {r["category"]: float(r["total"]) for r in rows}
        monthly_income = float(customer.annual_income or 60000.0) / 12.0
        return PersonalizedBudgetRecommender.recommend(
            monthly_income=monthly_income,
            category_spend=cat_spend,
        )

    @staticmethod
    def generate_compliance_report(
        *, period_start, period_end, report_type: str = "AML_SUMMARY", actor=None
    ) -> ComplianceReport:
        from apps.transfers.models import Transaction

        high_val = Transaction.objects.filter(
            created_at__date__gte=period_start,
            created_at__date__lte=period_end,
            amount__gte=Decimal("10000.00"),
        ).count()
        flagged = Transaction.objects.filter(
            created_at__date__gte=period_start,
            created_at__date__lte=period_end,
            is_flagged=True,
        ).count()
        open_alerts = FraudAlert.objects.filter(status=AlertStatus.OPEN).count()
        pending_kyc = Customer.objects.filter(
            kyc_status__in=[KYCStatus.PENDING, KYCStatus.UNDER_REVIEW]
        ).count()

        return ComplianceReport.objects.create(
            report_number=generate_reference("CMP", 8),
            report_type=report_type,
            period_start=period_start,
            period_end=period_end,
            high_value_tx_count=high_val,
            flagged_tx_count=flagged,
            open_fraud_alerts=open_alerts,
            pending_kyc_count=pending_kyc,
            generated_by=actor,
            summary_payload={
                "high_value_threshold": "10000.00",
                "high_value_tx_count": high_val,
                "flagged_tx_count": flagged,
                "open_fraud_alerts": open_alerts,
                "pending_kyc_count": pending_kyc,
            },
        )
