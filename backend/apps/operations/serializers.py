"""Serializers for AuditLog, Notification, and SupportTicket endpoints."""
from rest_framework import serializers

from .models import AuditLog, Notification, SupportTicket, TicketMessage


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_email",
            "action",
            "resource_type",
            "resource_id",
            "ip_address",
            "metadata",
            "status",
            "created_at",
        ]


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "id",
            "title",
            "message",
            "category",
            "channel",
            "is_read",
            "read_at",
            "metadata",
            "created_at",
        ]


class TicketMessageSerializer(serializers.ModelSerializer):
    sender_email = serializers.EmailField(source="sender.email", read_only=True)
    sender_role = serializers.CharField(source="sender.role", read_only=True)

    class Meta:
        model = TicketMessage
        fields = ["id", "sender", "sender_email", "sender_role", "body", "is_internal", "created_at"]
        read_only_fields = ["id", "sender", "sender_email", "sender_role", "created_at"]


class SupportTicketSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    messages = TicketMessageSerializer(many=True, read_only=True)

    class Meta:
        model = SupportTicket
        fields = [
            "id",
            "ticket_number",
            "user",
            "user_email",
            "assigned_to",
            "subject",
            "category",
            "priority",
            "status",
            "description",
            "resolution_notes",
            "messages",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "ticket_number",
            "user",
            "user_email",
            "status",
            "resolution_notes",
            "created_at",
            "updated_at",
        ]
