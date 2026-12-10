from django.contrib import admin

from .models import LedgerAccount, LedgerEntry, LedgerJournal, ReconciliationRecord

admin.site.register(LedgerAccount)
admin.site.register(LedgerJournal)
admin.site.register(LedgerEntry)
admin.site.register(ReconciliationRecord)
