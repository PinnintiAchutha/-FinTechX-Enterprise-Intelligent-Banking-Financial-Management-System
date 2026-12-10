from django.contrib import admin

from .models import ComplianceReport, CreditScoreRecord, FraudAlert, RiskAssessment

admin.site.register(FraudAlert)
admin.site.register(CreditScoreRecord)
admin.site.register(RiskAssessment)
admin.site.register(ComplianceReport)
