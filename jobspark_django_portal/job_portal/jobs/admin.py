"""
jobs/admin.py
Register Job and JobApplication models for admin management.
"""

from django.contrib import admin
from .models import Job, JobApplication, JobCategory


@admin.register(JobCategory)
class JobCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'recruiter', 'job_type', 'location', 'is_active', 'created_at', 'applicant_count')
    list_filter = ('job_type', 'experience_level', 'is_active', 'category')
    search_fields = ('title', 'recruiter__username', 'recruiter__company_name', 'location')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'updated_at')
    actions = ['activate_jobs', 'deactivate_jobs']

    def activate_jobs(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, 'Selected jobs have been activated.')
    activate_jobs.short_description = 'Activate selected jobs'

    def deactivate_jobs(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, 'Selected jobs have been deactivated.')
    deactivate_jobs.short_description = 'Deactivate selected jobs'


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('applicant', 'job', 'status', 'applied_at')
    list_filter = ('status',)
    search_fields = ('applicant__username', 'job__title')
    date_hierarchy = 'applied_at'
    readonly_fields = ('applied_at',)
