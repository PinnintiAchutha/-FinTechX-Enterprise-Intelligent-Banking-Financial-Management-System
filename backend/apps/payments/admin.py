from django.contrib import admin

from .models import PaymentGatewayTransaction, Refund

admin.site.register(PaymentGatewayTransaction)
admin.site.register(Refund)
