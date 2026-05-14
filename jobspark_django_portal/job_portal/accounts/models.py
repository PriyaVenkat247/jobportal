"""
accounts/models.py
Custom User model supporting two roles: Job Seeker and Recruiter.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Extended User model with role support.
    Inherits username, email, password, first_name, last_name from AbstractUser.
    """
    ROLE_CHOICES = (
        ('seeker', 'Job Seeker'),
        ('recruiter', 'Recruiter'),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='seeker',
        help_text='Determines what the user can do on the platform.'
    )
    phone = models.CharField(max_length=15, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    profile_pic = models.ImageField(
        upload_to='profile_pics/', blank=True, null=True
    )

    # --- Seeker-specific fields ---
    resume = models.FileField(
        upload_to='resumes/', blank=True, null=True,
        help_text='PDF or DOC resume file.'
    )
    skills = models.TextField(
        blank=True, null=True,
        help_text='Comma-separated skills, e.g. Python, Django, SQL'
    )
    experience_years = models.PositiveIntegerField(default=0)

    # --- Recruiter-specific fields ---
    company_name = models.CharField(max_length=150, blank=True, null=True)
    company_website = models.URLField(blank=True, null=True)
    company_description = models.TextField(blank=True, null=True)

    def is_seeker(self):
        return self.role == 'seeker'

    def is_recruiter(self):
        return self.role == 'recruiter'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
