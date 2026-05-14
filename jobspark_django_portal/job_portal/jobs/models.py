"""
jobs/models.py
Models for Job postings and Applications.
"""

from django.db import models
from django.conf import settings
from django.utils import timezone


class JobCategory(models.Model):
    """Job categories like Engineering, Marketing, Design, etc."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = 'Job Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Job(models.Model):
    """A job posting created by a Recruiter."""

    JOB_TYPE_CHOICES = (
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('remote', 'Remote'),
        ('freelance', 'Freelance'),
    )

    EXPERIENCE_LEVEL_CHOICES = (
        ('entry', 'Entry Level (0-2 years)'),
        ('mid', 'Mid Level (2-5 years)'),
        ('senior', 'Senior Level (5+ years)'),
        ('lead', 'Lead / Manager'),
    )

    # --- Core Fields ---
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posted_jobs',
        limit_choices_to={'role': 'recruiter'}
    )
    title = models.CharField(max_length=200)
    category = models.ForeignKey(
        JobCategory, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='jobs'
    )
    description = models.TextField()
    requirements = models.TextField(
        help_text='List of requirements, one per line.'
    )
    skills_required = models.TextField(
        help_text='Comma-separated skills, e.g. Python, Django, PostgreSQL'
    )

    # --- Job Details ---
    job_type = models.CharField(
        max_length=20, choices=JOB_TYPE_CHOICES, default='full_time'
    )
    experience_level = models.CharField(
        max_length=20, choices=EXPERIENCE_LEVEL_CHOICES, default='mid'
    )
    location = models.CharField(max_length=100)
    is_remote = models.BooleanField(default=False)

    # --- Salary ---
    salary_min = models.PositiveIntegerField(null=True, blank=True, help_text='Min salary in INR/year')
    salary_max = models.PositiveIntegerField(null=True, blank=True, help_text='Max salary in INR/year')
    salary_negotiable = models.BooleanField(default=False)

    # --- Status & Dates ---
    is_active = models.BooleanField(default=True)
    deadline = models.DateField(null=True, blank=True, help_text='Application deadline')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} at {self.recruiter.company_name or self.recruiter.username}"

    def is_expired(self):
        """Check if the job deadline has passed."""
        if self.deadline:
            return self.deadline < timezone.now().date()
        return False

    def get_salary_display_text(self):
        """Human-friendly salary range."""
        if self.salary_negotiable:
            return 'Negotiable'
        if self.salary_min and self.salary_max:
            return f'₹{self.salary_min:,} - ₹{self.salary_max:,}'
        if self.salary_min:
            return f'₹{self.salary_min:,}+'
        return 'Not Disclosed'

    def skills_list(self):
        """Return skills as a Python list."""
        return [s.strip() for s in self.skills_required.split(',') if s.strip()]

    def applicant_count(self):
        return self.applications.count()


class JobApplication(models.Model):
    """Tracks a Seeker's application for a specific Job."""

    STATUS_CHOICES = (
        ('pending', 'Pending Review'),
        ('shortlisted', 'Shortlisted'),
        ('interview', 'Interview Scheduled'),
        ('offered', 'Offer Extended'),
        ('rejected', 'Rejected'),
        ('withdrawn', 'Withdrawn'),
    )

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications',
        limit_choices_to={'role': 'seeker'}
    )
    cover_letter = models.TextField(
        blank=True, null=True,
        help_text='Optional cover letter for this application.'
    )
    resume_snapshot = models.FileField(
        upload_to='application_resumes/',
        blank=True, null=True,
        help_text='Resume at time of application (snapshot).'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    recruiter_notes = models.TextField(
        blank=True, null=True,
        help_text='Internal notes visible only to recruiter.'
    )

    class Meta:
        ordering = ['-applied_at']
        # Prevent duplicate applications
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f"{self.applicant.username} → {self.job.title}"
