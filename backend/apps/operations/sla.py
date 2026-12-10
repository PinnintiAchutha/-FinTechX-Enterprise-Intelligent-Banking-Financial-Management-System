"""Support ticket SLA classification based on priority targets."""
from datetime import datetime

from django.utils import timezone

from apps.operations.models import SupportTicket, TicketPriority, TicketStatus

SLA_HOURS_BY_PRIORITY = {
    TicketPriority.URGENT: 4,
    TicketPriority.HIGH: 12,
    TicketPriority.MEDIUM: 24,
    TicketPriority.LOW: 72,
}


def compute_ticket_sla_status(ticket: SupportTicket, now: datetime | None = None) -> dict:
    """Classify open/in-progress support tickets into ON_TIME, AT_RISK, or BREACHED."""
    sla_hours = SLA_HOURS_BY_PRIORITY.get(ticket.priority, 24)
    if ticket.status in {TicketStatus.RESOLVED, TicketStatus.CLOSED}:
        return {"ticket_number": ticket.ticket_number, "sla_status": "MET", "elapsed_hours": 0.0}

    ref = now or timezone.now()
    elapsed_hours = max(0.0, (ref - ticket.created_at).total_seconds() / 3600.0)
    if elapsed_hours > sla_hours:
        sla_status = "BREACHED"
    elif elapsed_hours >= sla_hours * 0.75:
        sla_status = "AT_RISK"
    else:
        sla_status = "ON_TIME"
    return {
        "ticket_number": ticket.ticket_number,
        "sla_hours_target": sla_hours,
        "elapsed_hours": round(elapsed_hours, 2),
        "sla_status": sla_status,
    }
