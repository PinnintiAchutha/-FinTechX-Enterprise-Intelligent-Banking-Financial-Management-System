"""Statistical z-score explainer for unusual transaction amounts."""
import numpy as np


def explain_transaction_deviation(*, amount: float, historical_amounts: list[float]) -> dict:
    """Compute z-score of a transaction amount relative to customer history."""
    if len(historical_amounts) < 2:
        return {"z_score": 0.0, "is_outlier": False, "baseline_mean": round(amount, 2)}

    arr = np.array(historical_amounts, dtype=float)
    mean = float(np.mean(arr))
    std = float(np.std(arr))
    z = 0.0 if std < 1e-6 else (float(amount) - mean) / std
    return {
        "z_score": round(z, 3),
        "is_outlier": abs(z) >= 2.5,
        "baseline_mean": round(mean, 2),
        "baseline_std": round(std, 2),
    }
