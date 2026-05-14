"""
accounts/forms.py
Registration, login, and profile update forms.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class SeekerRegistrationForm(UserCreationForm):
    """Registration form for Job Seekers."""
    email = forms.EmailField(required=True, help_text='Required. Enter a valid email.')
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    phone = forms.CharField(max_length=15, required=False)
    location = forms.CharField(max_length=100, required=False)
    skills = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g. Python, Django, React'}),
        required=False,
        help_text='Comma-separated list of your skills.'
    )
    experience_years = forms.IntegerField(min_value=0, max_value=50, initial=0, required=False)
    resume = forms.FileField(required=False, help_text='Upload your resume (PDF/DOC).')

    class Meta:
        model = User
        fields = [
            'username', 'first_name', 'last_name', 'email',
            'phone', 'location', 'skills', 'experience_years',
            'resume', 'password1', 'password2'
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'seeker'  # Force role to seeker
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class RecruiterRegistrationForm(UserCreationForm):
    """Registration form for Recruiters/Employers."""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    company_name = forms.CharField(max_length=150, required=True)
    company_website = forms.URLField(required=False)
    company_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}), required=False
    )
    phone = forms.CharField(max_length=15, required=False)
    location = forms.CharField(max_length=100, required=False)

    class Meta:
        model = User
        fields = [
            'username', 'first_name', 'last_name', 'email',
            'company_name', 'company_website', 'company_description',
            'phone', 'location', 'password1', 'password2'
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'recruiter'  # Force role to recruiter
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class CustomLoginForm(AuthenticationForm):
    """Custom login form with Bootstrap-friendly widgets."""
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control', 'placeholder': 'Password'
    }))


class SeekerProfileForm(forms.ModelForm):
    """Profile update form for Job Seekers."""
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'bio', 'location', 'skills', 'experience_years',
            'resume', 'profile_pic'
        ]
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
            'skills': forms.Textarea(attrs={'rows': 2}),
        }


class RecruiterProfileForm(forms.ModelForm):
    """Profile update form for Recruiters."""
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'bio', 'location', 'company_name', 'company_website',
            'company_description', 'profile_pic'
        ]
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
            'company_description': forms.Textarea(attrs={'rows': 3}),
        }
