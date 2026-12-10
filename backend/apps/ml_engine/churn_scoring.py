"""Customer retention and dormancy risk scoring helper."""


def score_customer_engagement(
    *, days_since_last_tx: int, monthly_tx_count: int, active_products_count: int
) -> dict:
    """Classify customer engagement into LOW, MEDIUM, or HIGH churn risk."""
    score = 0
    if days_since_last_tx > 60:
        score += 50
    elif days_since_last_tx > 30:
        score += 25
    if monthly_tx_count < 2:
        score += 30
    if active_products_count <= 1:
        score += 20

    risk = "HIGH" if score >= 65 else ("MEDIUM" if score >= 35 else "LOW")
    return {"churn_risk_score": min(100, score), "churn_risk_tier": risk}
