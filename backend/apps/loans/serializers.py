"""Serializers for Loan Products, Applications, Loans, EMIs, and EMI Calculator."""
from rest_framework import serializers

from .models import EMISchedule, Loan, LoanApplication, LoanProduct


class LoanProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanProduct
        fields = [
            "id",
            "code",
            "name",
            "min_amount",
            "max_amount",
            "min_tenure_months",
            "max_tenure_months",
            "annual_interest_rate",
            "processing_fee_percent",
            "description",
            "is_active",
        ]


class EMICalculatorSerializer(serializers.Serializer):
    principal = serializers.DecimalField(max_digits=14, decimal_places=2)
    annual_interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    tenure_months = serializers.IntegerField(min_value=1, max_value=360)


class LoanApplicationSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    customer_name = serializers.CharField(source="customer.user.full_name", read_only=True)

    class Meta:
        model = LoanApplication
        fields = [
            "id",
            "application_number",
            "customer",
            "customer_name",
            "product",
            "product_name",
            "disbursement_account",
            "requested_amount",
            "tenure_months",
            "purpose",
            "annual_income_declared",
            "existing_monthly_debt",
            "ml_eligibility_score",
            "ml_recommended_decision",
            "status",
            "review_notes",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "application_number",
            "customer",
            "ml_eligibility_score",
            "ml_recommended_decision",
            "status",
            "review_notes",
            "created_at",
        ]


class EMIScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = EMISchedule
        fields = [
            "id",
            "installment_number",
            "due_date",
            "principal_component",
            "interest_component",
            "total_emi",
            "penalty_amount",
            "remaining_balance",
            "status",
            "paid_at",
            "transaction_reference",
        ]


class LoanSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="application.product.name", read_only=True)
    customer_name = serializers.CharField(source="customer.user.full_name", read_only=True)
    emi_schedule = EMIScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = Loan
        fields = [
            "id",
            "loan_number",
            "customer",
            "customer_name",
            "product_name",
            "disbursement_account",
            "principal_amount",
            "annual_interest_rate",
            "tenure_months",
            "emi_amount",
            "outstanding_principal",
            "total_interest_payable",
            "status",
            "disbursed_at",
            "next_due_date",
            "emi_schedule",
            "created_at",
        ]
