from django.contrib import admin

from .models import Customer, KYCDocument

admin.site.register(Customer)
admin.site.register(KYCDocument)
