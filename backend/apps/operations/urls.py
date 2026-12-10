"""URL routes for audit logs, notifications, and support tickets."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AuditLogViewSet, NotificationViewSet, SupportTicketViewSet

router = DefaultRouter()
router.register("audit-logs", AuditLogViewSet, basename="audit-logs")
router.register("notifications", NotificationViewSet, basename="notifications")
router.register("support-tickets", SupportTicketViewSet, basename="support-tickets")

urlpatterns = [
    path("", include(router.urls)),
]
