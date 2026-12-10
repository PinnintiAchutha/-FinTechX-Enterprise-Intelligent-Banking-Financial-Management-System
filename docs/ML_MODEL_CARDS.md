# ML Model Cards – FinTechX Local AI Engine

All models run locally using Scikit-learn, Pandas, NumPy, and Joblib with zero external paid APIs.

| Model Artifact | Algorithm | Target | Evaluation Metric |
|---|---|---|---|
| `fraud_classifier.joblib` | `RandomForestClassifier(n_estimators=80)` | Binary `is_fraud` | Accuracy `0.926` |
| `anomaly_detector.joblib` | `IsolationForest(contamination=0.05)` | Outlier score | Unsupervised |
| `credit_score_regressor.joblib` | `GradientBoostingRegressor` | Score `[300, 850]` | $R^2$ `0.8914` |
| `credit_risk_classifier.joblib` | `StandardScaler + LogisticRegression` | Binary `default_risk` | Accuracy `0.9175` |
| `loan_eligibility_classifier.joblib` | `RandomForestClassifier(n_estimators=80)` | Binary `eligible` | Accuracy `1.0` |
| `customer_segmenter.joblib` | `StandardScaler + KMeans(k=4)` | 4 Behavioral Clusters | Silhouette `0.1619` |

## Explainability & Forecasting Extensions
- `apps.ml_engine.explainability`: Ranks feature importances for fraud & loan classifiers.
- `apps.ml_engine.credit_simulator`: What-if credit score projections.
- `apps.ml_engine.cashflow_forecast`: Linear-trend monthly cashflow forecasting.
- `apps.ml_engine.anomaly_explainer`: Per-transaction z-score outlier explanation.
