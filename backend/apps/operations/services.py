"""Services for AuditLog, Notification, and SupportTicket workflows."""
from typing import Any

from django.utils import timezone

from apps.common.exceptions import ValidationDomainError
from apps.common.utils import generate_reference

from .models import (
    AuditLog,
    Notification,
    NotificationCategory,
    NotificationChannel,
    SupportTicket,
    TicketMessage,
    TicketStatus,
)


class AuditService:
    """Creates structured immutable audit records."""

    @staticmethod
    def log(
        *,
        action: str,
        resource_type: str,
        resource_id: str = "",
        actor=None,
        request=None,
        metadata: dict[str, Any] | None = None,
        status: str = "SUCCESS",
    ) -> AuditLog:
        ip_address = None
        user_agent = ""
        merged_meta = dict(metadata or {})
        if request is not None:
            ip_address = request.META.get("REMOTE_ADDR")
            user_agent = (request.META.get("HTTP_USER_AGENT") or "")[:255]
            if hasattr(request, "trace_id"):
                merged_meta.setdefault("trace_id", request.trace_id)
        actor_obj = actor if (actor and getattr(actor, "is_authenticated", False)) else None
        actor_email = getattr(actor_obj, "email", "") if actor_obj else ""
        return AuditLog.objects.create(
            actor=actor_obj,
            actor_email=actor_email,
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id),
            ip_address=ip_address,
            user_agent=user_agent,
            metadata=merged_meta,
            status=status,
        )


class NotificationService:
    """Creates and manages in-app and simulated channel notifications."""

    @staticmethod
    def notify(
        *,
        user,
        title: str,
        message: str,
        category: str = NotificationCategory.SYSTEM,
        channel: str = NotificationChannel.IN_APP,
        metadata: dict[str, Any] | None = None,
    ) -> Notification:
        return Notification.objects.create(
            user=user,
            title=title,
            message=message,
            category=category,
            channel=channel,
            metadata=metadata or {},
        )

    @staticmethod
    def mark_read(notification: Notification) -> Notification:
        if not notification.is_read:
            notification.is_read = True
            notification.read_at = timezone.now()
            notification.save(update_fields=["is_read", "read_at", "updated_at"])
        return notification

    @staticmethod
    def mark_all_read(user) -> int:
        return Notification.objects.filter(user=user, is_read=False).update(
            is_read=True, read_at=timezone.now()
        )


class SupportService:
    """Handles customer support ticket lifecycle and responses."""

    @staticmethod
    def create_ticket(
        *,
        user,
        subject: str,
        description: str,
        category: str = "GENERAL",
        priority: str = "MEDIUM",
    ) -> SupportTicket:
        ticket = SupportTicket.objects.create(
            ticket_number=generate_reference("TKT", 8),
            user=user,
            subject=subject,
            description=description,
            category=category,
            priority=priority,
        )
        NotificationService.notify(
            user=user,
            title=f"Support Ticket Created ({ticket.ticket_number})",
            message=f"Your ticket '{subject}' has been logged and queued for support review.",
            category=NotificationCategory.SYSTEM,
        )
        return ticket

    @staticmethod
    def add_reply(*, ticket: SupportTicket, sender, body: str, is_internal: bool = False) -> TicketMessage:
        if ticket.status == TicketStatus.CLOSED:
            raise ValidationDomainError("Cannot reply to a closed support ticket.")
        msg = TicketMessage.objects.create(
            ticket=ticket,
            sender=sender,
            body=body,
            is_internal=is_internal,
        )
        if sender != ticket.user and ticket.status == TicketStatus.OPEN:
            ticket.status = TicketStatus.IN_PROGRESS
            ticket.save(update_fields=["status", "updated_at"])
        return msg

    @staticmethod
    def resolve_ticket(*, ticket: SupportTicket, resolver, resolution_notes: str) -> SupportTicket:
        ticket.status = TicketStatus.RESOLVED
        ticket.assigned_to = resolver
        ticket.resolution_notes = resolution_notes
        ticket.save(update_fields=["status", "assigned_to", "resolution_notes", "updated_at"])
        NotificationService.notify(
            user=ticket.user,
            title=f"Support Ticket Resolved ({ticket.ticket_number})",
            message=resolution_notes or "Your support ticket has been resolved.",
            category=NotificationCategory.SYSTEM,
        )
        return ticket
