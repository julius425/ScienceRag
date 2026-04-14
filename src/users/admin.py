from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from src.users.models import APIKey, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["email", "username", "is_staff", "is_active", "date_joined"]
    search_fields = ["email", "username"]
    ordering = ["-date_joined"]
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Profile", {"fields": ()}),
    )


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ["name", "key", "user", "is_active", "created_at", "last_used_at"]
    list_filter = ["is_active"]
    search_fields = ["name", "user__email"]
    readonly_fields = ["key", "created_at", "last_used_at"]

    def save_model(self, request, obj, form, change):
        if not change and not obj.key:
            from src.users.auth import generate_api_key
            obj.key = generate_api_key()
        super().save_model(request, obj, form, change)
