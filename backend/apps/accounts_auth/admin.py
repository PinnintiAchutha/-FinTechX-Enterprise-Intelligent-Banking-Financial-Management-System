"""Django admin registrations for accounts_auth."""
from django.contrib import admin

from .models import MFAChallenge, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "username", "full_name", "role", "is_active", "created_at")
    list_filter = ("role", "is_active", "mfa_enabled")
    search_fields = ("email", "username", "first_name", "last_name")


@admin.register(MFAChallenge)
class MFAChallengeAdmin(admin.ModelAdmin):
    list_display = ("user", "purpose", "is_used", "expires_at", "created_at")
    list_filter = ("purpose", "is_used")
