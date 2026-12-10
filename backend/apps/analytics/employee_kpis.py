"""Employee operational throughput and SLA completion rate KPIs."""
from apps.customers.models import Customer, KYCStatus
from apps.operations.models import SupportTicket, TicketStatus


def compute_employee_operations_kpis() -> dict:
    """Measure KYC verification rate and support ticket resolution rate."""
    total_customers = Customer.objects.count()
    verified_customers = Customer.objects.filter(kyc_status=KYCStatus.VERIFIED).count()
    total_tickets = SupportTicket.objects.count()
    resolved_tickets = SupportTicket.objects.filter(
        status__in=[TicketStatus.RESOLVED, TicketStatus.CLOSED]
    ).count()
    return {
        "kyc_verification_rate_percent": (
            round((verified_customers / total_customers) * 100.0, 2) if total_customers else 0.0
        ),
        "ticket_resolution_rate_percent": (
            round((resolved_tickets / total_tickets) * 100.0, 2) if total_tickets else 0.0
        ),
        "total_customers": total_customers,
        "total_tickets": total_tickets,
    }
