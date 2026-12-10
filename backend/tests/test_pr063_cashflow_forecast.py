"""Tests for NumPy monthly cashflow forecaster (PR 063)."""
from apps.ml_engine.cashflow_forecast import forecast_monthly_cashflow


def test_forecast_monthly_cashflow():
    proj = forecast_monthly_cashflow(historical_net_flows=[1000.0, 1200.0, 1400.0, 1600.0], horizon_months=2)
    assert len(proj) == 2
    assert proj[0]["projected_net_flow"] == 1800.0
    assert proj[1]["projected_net_flow"] == 2000.0

    empty = forecast_monthly_cashflow(historical_net_flows=[], horizon_months=2)
    assert empty[0]["projected_net_flow"] == 0.0
