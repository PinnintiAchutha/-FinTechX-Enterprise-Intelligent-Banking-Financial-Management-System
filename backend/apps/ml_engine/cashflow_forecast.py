"""NumPy linear-trend monthly cashflow forecasting helper."""
import numpy as np


def forecast_monthly_cashflow(*, historical_net_flows: list[float], horizon_months: int = 3) -> list[dict]:
    """Fit a linear trend over historical monthly net cashflows and project ahead."""
    if not historical_net_flows:
        return [{"month_offset": i + 1, "projected_net_flow": 0.0} for i in range(horizon_months)]
    if len(historical_net_flows) == 1:
        val = round(float(historical_net_flows[0]), 2)
        return [{"month_offset": i + 1, "projected_net_flow": val} for i in range(horizon_months)]

    x = np.arange(len(historical_net_flows), dtype=float)
    y = np.array(historical_net_flows, dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    forecasts = []
    start_idx = len(historical_net_flows)
    for i in range(horizon_months):
        pred = float(slope * (start_idx + i) + intercept)
        forecasts.append({"month_offset": i + 1, "projected_net_flow": round(pred, 2)})
    return forecasts
