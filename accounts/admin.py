from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """
    Enhanced UserAdmin to manage custom role, campus ID, and phone number in Django Admin.
    """
    list_display = ('username', 'email', 'role', 'campus_id', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Campus Details & Role', {
            'fields': ('role', 'campus_id', 'phone'),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Campus Details & Role', {
            'fields': ('role', 'campus_id', 'phone'),
        }),
    )
