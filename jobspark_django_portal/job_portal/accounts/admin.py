"""
accounts/admin.py
Register custom User model with admin panel.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Extended admin for our custom User model."""
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'company_name')
    ordering = ('-date_joined',)

    # Add role and company fields to the admin fieldsets
    fieldsets = UserAdmin.fieldsets + (
        ('Role & Profile', {
            'fields': ('role', 'phone', 'bio', 'location', 'profile_pic')
        }),
        ('Seeker Info', {
            'fields': ('resume', 'skills', 'experience_years'),
            'classes': ('collapse',)
        }),
        ('Recruiter Info', {
            'fields': ('company_name', 'company_website', 'company_description'),
            'classes': ('collapse',)
        }),
    )
