from django.contrib import admin

from .models import Beneficiary, IdempotencyRecord, ScheduledTransfer, Transaction

admin.site.register(Beneficiary)
admin.site.register(Transaction)
admin.site.register(IdempotencyRecord)
admin.site.register(ScheduledTransfer)
