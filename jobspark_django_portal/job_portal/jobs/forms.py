"""
jobs/forms.py
Forms for creating/editing jobs and submitting applications.
"""

from django import forms
from .models import Job, JobApplication, JobCategory


class JobPostForm(forms.ModelForm):
    """Form for recruiters to post or edit jobs."""

    class Meta:
        model = Job
        exclude = ['recruiter', 'created_at', 'updated_at']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Describe the role and responsibilities...'}),
            'requirements': forms.Textarea(attrs={'rows': 4, 'placeholder': 'List requirements, one per line...'}),
            'skills_required': forms.TextInput(attrs={'placeholder': 'e.g. Python, Django, PostgreSQL, REST APIs'}),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Senior Backend Engineer'}),
            'location': forms.TextInput(attrs={'placeholder': 'e.g. Bangalore, India or Remote'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        salary_min = cleaned_data.get('salary_min')
        salary_max = cleaned_data.get('salary_max')

        if salary_min and salary_max:
            if salary_min > salary_max:
                raise forms.ValidationError(
                    'Minimum salary cannot be greater than maximum salary.'
                )
        return cleaned_data


class JobApplicationForm(forms.ModelForm):
    """Form for job seekers to apply to a job."""

    class Meta:
        model = JobApplication
        fields = ['cover_letter', 'resume_snapshot']
        widgets = {
            'cover_letter': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Tell the recruiter why you\'re a great fit...'
            }),
        }
        labels = {
            'resume_snapshot': 'Upload Resume (optional — uses your profile resume if not uploaded)',
            'cover_letter': 'Cover Letter (optional)',
        }


class JobSearchForm(forms.Form):
    """Search and filter form for the job listing page."""
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Job title, skills, or company...',
            'class': 'form-control'
        })
    )
    location = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'City or Remote', 'class': 'form-control'})
    )
    job_type = forms.ChoiceField(
        required=False,
        choices=[('', 'All Types')] + list(Job.JOB_TYPE_CHOICES),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    experience_level = forms.ChoiceField(
        required=False,
        choices=[('', 'All Levels')] + list(Job.EXPERIENCE_LEVEL_CHOICES),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    category = forms.ModelChoiceField(
        required=False,
        queryset=JobCategory.objects.all(),
        empty_label='All Categories',
        widget=forms.Select(attrs={'class': 'form-select'})
    )


class ApplicationStatusForm(forms.ModelForm):
    """Form for recruiters to update application status."""
    class Meta:
        model = JobApplication
        fields = ['status', 'recruiter_notes']
        widgets = {
            'recruiter_notes': forms.Textarea(attrs={'rows': 3}),
        }
