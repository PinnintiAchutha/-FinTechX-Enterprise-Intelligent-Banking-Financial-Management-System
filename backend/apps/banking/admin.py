from django.contrib import admin

from .models import AccountStatement, BankAccount, FixedDepositDetail, RecurringDepositDetail

admin.site.register(BankAccount)
admin.site.register(FixedDepositDetail)
admin.site.register(RecurringDepositDetail)
admin.site.register(AccountStatement)
