from django.contrib import admin

from .models import EMISchedule, Loan, LoanApplication, LoanProduct

admin.site.register(LoanProduct)
admin.site.register(LoanApplication)
admin.site.register(Loan)
admin.site.register(EMISchedule)
