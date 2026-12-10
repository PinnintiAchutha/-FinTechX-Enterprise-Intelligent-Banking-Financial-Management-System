"""Tests for Synthetic Datasets, Local ML Models, Fraud Engine, Compliance, and Analytics."""
from datetime import timedelta
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.accounts_auth.services import AuthService
from apps.ml_engine.services import (
    CreditRiskService,
    CustomerSegmentationService,
    FraudMLService,
    LoanEligibilityService,
    PersonalizedBudgetRecommender,
)
from apps.ml_engine.synthetic_datasets import (
    generate_credit_dataset,
    generate_fraud_dataset,
    generate_loan_eligibility_dataset,
    generate_segmentation_dataset,
)
from apps.ml_engine.train_models import train_and_save_all_models
from apps.risk_fraud.models import AlertStatus, FraudAlert
from apps.risk_fraud.services import RiskFraudService
from django.core.management import call_command
from django.utils import timezone


@pytest.mark.ml
@pytest.mark.django_db
class TestMLRiskAndAnalytics:
    def test_synthetic_datasets_shapes_and_columns(self):
        assert len(generate_fraud_dataset(300)) == 300
        assert len(generate_credit_dataset(300)) == 300
        assert len(generate_loan_eligibility_dataset(300)) == 300
        assert len(generate_segmentation_dataset(300)) == 300

    def test_train_models_and_save_joblib_artifacts(self, tmp_path):
        metrics = train_and_save_all_models(tmp_path)
        assert metrics["fraud_classifier_accuracy"] > 0.75
        assert metrics["credit_score_r2"] > 0.70
        assert metrics["loan_eligibility_accuracy"] > 0.80
        assert (tmp_path / "fraud_classifier.joblib").exists()
        assert (tmp_path / "anomaly_detector.joblib").exists()
        assert (tmp_path / "credit_score_regressor.joblib").exists()
        assert (tmp_path / "credit_risk_classifier.joblib").exists()
        assert (tmp_path / "loan_eligibility_classifier.joblib").exists()
        assert (tmp_path / "customer_segmenter.joblib").exists()

    @pytest.mark.parametrize(
        "amount,hour,velocity,ratio,new_ben",
        [
            (45.0, 14, 1, 0.01, False),
            (35000.0, 2, 14, 0.98, True),
            (12000.0, 23, 9, 0.85, True),
        ],
    )
    def test_fraud_ml_predictions_valid_bounds(self, amount, hour, velocity, ratio, new_ben):
        pred = FraudMLService.predict(
            amount=amount,
            hour_of_day=hour,
            tx_velocity_24h=velocity,
            amount_to_balance_ratio=ratio,
            is_new_beneficiary=new_ben,
        )
        assert 0.0 <= pred["fraud_probability"] <= 1.0
        assert isinstance(pred["is_unusual_anomaly"], bool)

    @pytest.mark.parametrize(
        "income,dti,util,late,kyc",
        [
            (150000.0, 0.12, 0.10, 0, True),
            (35000.0, 0.65, 0.88, 4, False),
            (80000.0, 0.30, 0.35, 1, True),
        ],
    )
    def test_credit_risk_predictions_in_range(self, income, dti, util, late, kyc):
        res = CreditRiskService.predict(
            annual_income=income,
            debt_to_income=dti,
            credit_utilization=util,
            late_payments_12m=late,
            account_age_months=48,
            avg_balance=8500.0,
            kyc_verified=kyc,
        )
        assert 300 <= res["predicted_credit_score"] <= 850
        assert 0.0 <= res["default_probability"] <= 1.0

    def test_loan_eligibility_and_segmentation_and_budget_recommender(self):
        elig = LoanEligibilityService.predict_eligibility(
            annual_income=140000.0,
            requested_amount=20000.0,
            tenure_months=36,
            existing_monthly_debt=300.0,
            proposed_emi=650.0,
            kyc_verified=True,
        )
        assert elig["recommended_decision"] == "APPROVE"

        seg = CustomerSegmentationService.segment(
            monthly_spend=2500.0,
            savings_rate=0.32,
            tx_frequency=18,
            discretionary_ratio=0.25,
            digital_channel_share=0.9,
        )
        assert "segment_label" in seg

        rec = PersonalizedBudgetRecommender.recommend(
            monthly_income=5000.0,
            category_spend={"DINING": 1200.0, "SHOPPING": 1400.0, "GROCERIES": 600.0},
        )
        assert len(rec["recommendations"]) >= 1

    def test_high_value_transfer_flags_fraud_alert_and_analyst_resolves(
        self, funded_account, second_customer_account, role_clients
    ):
        eval_res = RiskFraudService.evaluate_transfer(
            source_account=funded_account,
            destination_account=second_customer_account,
            amount=Decimal("18500.00"),
            channel="API",
        )
        assert eval_res["is_flagged"] is True
        alert = FraudAlert.objects.filter(customer=funded_account.customer).first()
        assert alert is not None

        analyst_client, _ = role_clients[UserRole.RISK_ANALYST]
        resolve_res = analyst_client.post(
            f"/api/v1/risk/fraud-alerts/{alert.id}/resolve/",
            {"status": AlertStatus.FALSE_POSITIVE, "notes": "Verified wire with client"},
            format="json",
        )
        assert resolve_res.status_code == 200
        assert resolve_res.data["status"] == AlertStatus.FALSE_POSITIVE

    def test_ml_insights_and_compliance_report_endpoints(
        self, api_client, funded_account, role_clients
    ):
        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        ins = api_client.get("/api/v1/risk/ml-insights/")
        assert ins.status_code == 200
        assert "credit_score" in ins.data
        assert "budget_recommendations" in ins.data

        analyst_client, _ = role_clients[UserRole.RISK_ANALYST]
        today = timezone.now().date()
        comp = analyst_client.post(
            "/api/v1/risk/compliance/generate/",
            {
                "period_start": str(today - timedelta(days=30)),
                "period_end": str(today),
                "report_type": "AML_SUMMARY",
            },
            format="json",
        )
        assert comp.status_code == 201
        assert "report_number" in comp.data

    def test_seed_demo_data_command_is_idempotent(self):
        call_command("seed_demo_data")
        call_command("seed_demo_data")
