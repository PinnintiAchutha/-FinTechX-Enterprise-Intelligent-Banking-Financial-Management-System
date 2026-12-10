from django.contrib import admin

from .models import AuditLog, Notification, SupportTicket, TicketMessage

admin.site.register(AuditLog)
admin.site.register(Notification)
admin.site.register(SupportTicket)
admin.site.register(TicketMessage)
