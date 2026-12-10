"""Views for Audit Logs, Notifications, and Customer Support Tickets."""
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts_auth.models import UserRole
from apps.accounts_auth.permissions import IsEmployeeOrAbove

from .models import AuditLog, Notification, SupportTicket
from .serializers import AuditLogSerializer, NotificationSerializer, SupportTicketSerializer
from .services import AuditService, NotificationService, SupportService


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsEmployeeOrAbove]
    filterset_fields = ["action", "resource_type", "status"]
    search_fields = ["actor_email", "action", "resource_type", "resource_id"]


class NotificationViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category", "is_read"]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=["post"], url_path="mark-read")
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        NotificationService.mark_read(notification)
        return Response(NotificationSerializer(notification).data)

    @action(detail=False, methods=["post"], url_path="mark-all-read")
    def mark_all_read(self, request):
        updated = NotificationService.mark_all_read(request.user)
        return Response({"updated_count": updated})


class SupportTicketViewSet(viewsets.ModelViewSet):
    serializer_class = SupportTicketSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "priority", "category"]
    search_fields = ["ticket_number", "subject", "description"]

    def get_queryset(self):
        user = self.request.user
        if user.role in {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.ADMIN}:
            return SupportTicket.objects.prefetch_related("messages").all()
        return SupportTicket.objects.prefetch_related("messages").filter(user=user)

    def perform_create(self, serializer):
        ticket = SupportService.create_ticket(
            user=self.request.user,
            subject=serializer.validated_data["subject"],
            description=serializer.validated_data["description"],
            category=serializer.validated_data.get("category", "GENERAL"),
            priority=serializer.validated_data.get("priority", "MEDIUM"),
        )
        serializer.instance = ticket
        AuditService.log(
            actor=self.request.user,
            action="SUPPORT_TICKET_CREATED",
            resource_type="SupportTicket",
            resource_id=str(ticket.id),
            request=self.request,
        )

    @action(detail=True, methods=["post"], url_path="reply")
    def reply(self, request, pk=None):
        ticket = self.get_object()
        body = (request.data.get("body") or "").strip()
        is_internal = bool(request.data.get("is_internal", False)) and request.user.role != UserRole.CUSTOMER
        if not body:
            return Response({"detail": "Reply body is required."}, status=400)
        SupportService.add_reply(
            ticket=ticket,
            sender=request.user,
            body=body,
            is_internal=is_internal,
        )
        return Response(SupportTicketSerializer(ticket).data)

    @action(detail=True, methods=["post"], url_path="resolve", permission_classes=[IsEmployeeOrAbove])
    def resolve(self, request, pk=None):
        ticket = self.get_object()
        notes = request.data.get("resolution_notes", "Resolved by support team.")
        SupportService.resolve_ticket(ticket=ticket, resolver=request.user, resolution_notes=notes)
        AuditService.log(
            actor=request.user,
            action="SUPPORT_TICKET_RESOLVED",
            resource_type="SupportTicket",
            resource_id=str(ticket.id),
            request=request,
        )
        return Response(SupportTicketSerializer(ticket).data)
