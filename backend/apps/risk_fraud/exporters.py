"""Safe CSV exporters for fraud alerts and compliance reports."""
from apps.common.export_utils import render_safe_csv
from apps.risk_fraud.models import ComplianceReport, FraudAlert


def export_fraud_alerts_csv() -> str:
    """Export all fraud alerts with formula-injection protection."""
    headers = ["Alert Ref", "Customer", "Amount", "Risk Score", "Severity", "Status", "Reasons"]
    rows = [
        [
            a.alert_reference,
            a.customer.customer_number,
            str(a.amount),
            str(a.risk_score),
            a.severity,
            a.status,
            "; ".join(a.reasons or []),
        ]
        for a in FraudAlert.objects.select_related("customer").all()
    ]
    return render_safe_csv(headers, rows)


def export_compliance_report_csv(report: ComplianceReport) -> str:
    """Export key compliance metrics for regulatory review."""
    headers = ["Report #", "Type", "Start", "End", "High Value Txs", "Flagged Txs", "Open Alerts", "Pending KYC"]
    rows = [
        [
            report.report_number,
            report.report_type,
            str(report.period_start),
            str(report.period_end),
            report.high_value_tx_count,
            report.flagged_tx_count,
            report.open_fraud_alerts,
            report.pending_kyc_count,
        ]
    ]
    return render_safe_csv(headers, rows)
