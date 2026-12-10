"""Local Scikit-learn training pipeline saving models as Joblib artifacts."""
import json
from pathlib import Path

import joblib
from django.conf import settings
from sklearn.cluster import KMeans
from sklearn.ensemble import GradientBoostingRegressor, IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, r2_score, silhouette_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .synthetic_datasets import (
    export_all_synthetic_datasets,
    generate_credit_dataset,
    generate_fraud_dataset,
    generate_loan_eligibility_dataset,
    generate_segmentation_dataset,
)

SEGMENT_LABELS = {
    0: "High-Net-Worth Saver",
    1: "Active Digital Spender",
    2: "Credit-Focused Builder",
    3: "Balanced Core Customer",
}


def train_and_save_all_models(models_dir: Path | None = None) -> dict:
    """Train all FinTechX ML models on synthetic data and persist Joblib artifacts."""
    target_dir = Path(models_dir or settings.ML_MODELS_DIR)
    target_dir.mkdir(parents=True, exist_ok=True)
    export_all_synthetic_datasets(target_dir)

    metrics = {}

    # 1. Fraud Detection Classifier + IsolationForest Anomaly Detector
    fraud_df = generate_fraud_dataset()
    fraud_features = [
        "amount",
        "hour_of_day",
        "tx_velocity_24h",
        "amount_to_balance_ratio",
        "is_new_beneficiary",
        "channel_code",
    ]
    X_f, y_f = fraud_df[fraud_features], fraud_df["is_fraud"]
    X_f_tr, X_f_te, y_f_tr, y_f_te = train_test_split(X_f, y_f, test_size=0.2, random_state=42)
    fraud_clf = RandomForestClassifier(n_estimators=80, max_depth=8, random_state=42)
    fraud_clf.fit(X_f_tr, y_f_tr)
    metrics["fraud_classifier_accuracy"] = round(
        float(accuracy_score(y_f_te, fraud_clf.predict(X_f_te))), 4
    )
    joblib.dump(fraud_clf, target_dir / "fraud_classifier.joblib")

    normal_tx = X_f[y_f == 0]
    anomaly_det = IsolationForest(contamination=0.05, random_state=42)
    anomaly_det.fit(normal_tx)
    joblib.dump(anomaly_det, target_dir / "anomaly_detector.joblib")

    # 2. Credit Score Regressor & Default Risk Classifier
    credit_df = generate_credit_dataset()
    credit_features = [
        "annual_income",
        "debt_to_income",
        "credit_utilization",
        "late_payments_12m",
        "account_age_months",
        "avg_balance",
        "kyc_verified",
    ]
    X_c = credit_df[credit_features]
    X_c_tr, X_c_te, y_cs_tr, y_cs_te = train_test_split(
        X_c, credit_df["credit_score"], test_size=0.2, random_state=42
    )
    score_reg = GradientBoostingRegressor(n_estimators=100, random_state=42)
    score_reg.fit(X_c_tr, y_cs_tr)
    metrics["credit_score_r2"] = round(float(r2_score(y_cs_te, score_reg.predict(X_c_te))), 4)
    joblib.dump(score_reg, target_dir / "credit_score_regressor.joblib")

    X_cr_tr, X_cr_te, y_cr_tr, y_cr_te = train_test_split(
        X_c, credit_df["default_risk"], test_size=0.2, random_state=42
    )
    risk_pipe = Pipeline(
        [("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=500, random_state=42))]
    )
    risk_pipe.fit(X_cr_tr, y_cr_tr)
    metrics["credit_risk_accuracy"] = round(
        float(accuracy_score(y_cr_te, risk_pipe.predict(X_cr_te))), 4
    )
    joblib.dump(risk_pipe, target_dir / "credit_risk_classifier.joblib")

    # 3. Loan Eligibility Classifier
    loan_df = generate_loan_eligibility_dataset()
    loan_features = [
        "annual_income",
        "requested_amount",
        "tenure_months",
        "existing_monthly_debt",
        "proposed_emi",
        "dti_ratio",
        "kyc_verified",
    ]
    X_l, y_l = loan_df[loan_features], loan_df["eligible"]
    X_l_tr, X_l_te, y_l_tr, y_l_te = train_test_split(X_l, y_l, test_size=0.2, random_state=42)
    loan_clf = RandomForestClassifier(n_estimators=80, max_depth=8, random_state=42)
    loan_clf.fit(X_l_tr, y_l_tr)
    metrics["loan_eligibility_accuracy"] = round(
        float(accuracy_score(y_l_te, loan_clf.predict(X_l_te))), 4
    )
    joblib.dump(loan_clf, target_dir / "loan_eligibility_classifier.joblib")

    # 4. Customer Behavioral Segmentation (KMeans)
    seg_df = generate_segmentation_dataset()
    seg_pipe = Pipeline(
        [("scaler", StandardScaler()), ("kmeans", KMeans(n_clusters=4, n_init=10, random_state=42))]
    )
    clusters = seg_pipe.fit_predict(seg_df)
    metrics["segmentation_silhouette"] = round(
        float(silhouette_score(seg_pipe.named_steps["scaler"].transform(seg_df), clusters)), 4
    )
    joblib.dump(seg_pipe, target_dir / "customer_segmenter.joblib")

    with (target_dir / "model_metrics.json").open("w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)

    return metrics
