"""
accounts/views.py
Handles user registration, login, logout, dashboard, and profile management.
"""

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from .forms import (
    SeekerRegistrationForm, RecruiterRegistrationForm,
    CustomLoginForm, SeekerProfileForm, RecruiterProfileForm
)
from jobs.models import JobApplication, Job


def register_seeker(request):
    """Register a new Job Seeker account."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = SeekerRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your seeker account has been created.')
            return redirect('seeker_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SeekerRegistrationForm()

    return render(request, 'accounts/register_seeker.html', {'form': form})


def register_recruiter(request):
    """Register a new Recruiter account."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RecruiterRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your recruiter account has been created.')
            return redirect('recruiter_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RecruiterRegistrationForm()

    return render(request, 'accounts/register_recruiter.html', {'form': form})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            # Redirect based on role
            next_url = request.GET.get('next', '')
            if next_url:
                return redirect(next_url)
            if user.is_recruiter():
                return redirect('recruiter_dashboard')
            return redirect('seeker_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = CustomLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@require_http_methods(['POST', 'GET'])
@login_required
def logout_view(request):
    """Log the user out."""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def seeker_dashboard(request):
    """Dashboard for Job Seekers showing their applications."""
    if not request.user.is_seeker():
        messages.warning(request, 'Access denied. This dashboard is for Job Seekers.')
        return redirect('recruiter_dashboard')

    applications = JobApplication.objects.filter(
        applicant=request.user
    ).select_related('job', 'job__recruiter').order_by('-applied_at')

    context = {
        'applications': applications,
        'total_applied': applications.count(),
        'pending': applications.filter(status='pending').count(),
        'shortlisted': applications.filter(status='shortlisted').count(),
        'rejected': applications.filter(status='rejected').count(),
    }
    return render(request, 'accounts/seeker_dashboard.html', context)


@login_required
def recruiter_dashboard(request):
    """Dashboard for Recruiters showing their job postings and applicant counts."""
    if not request.user.is_recruiter():
        messages.warning(request, 'Access denied. This dashboard is for Recruiters.')
        return redirect('seeker_dashboard')

    jobs = Job.objects.filter(recruiter=request.user).order_by('-created_at')
    total_applicants = sum(j.applications.count() for j in jobs)

    context = {
        'jobs': jobs,
        'total_jobs': jobs.count(),
        'active_jobs': jobs.filter(is_active=True).count(),
        'total_applicants': total_applicants,
    }
    return render(request, 'accounts/recruiter_dashboard.html', context)


@login_required
def profile_view(request):
    """View and update user profile."""
    user = request.user

    if request.method == 'POST':
        if user.is_seeker():
            form = SeekerProfileForm(request.POST, request.FILES, instance=user)
        else:
            form = RecruiterProfileForm(request.POST, request.FILES, instance=user)

        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors.')
    else:
        if user.is_seeker():
            form = SeekerProfileForm(instance=user)
        else:
            form = RecruiterProfileForm(instance=user)

    return render(request, 'accounts/profile.html', {'form': form})
