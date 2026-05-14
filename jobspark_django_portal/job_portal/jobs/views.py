"""
jobs/views.py
All views for job listing, detail, posting, application management.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Job, JobApplication, JobCategory
from .forms import JobPostForm, JobApplicationForm, JobSearchForm, ApplicationStatusForm


# ---------------------------------------------------------------------------
# Public Views
# ---------------------------------------------------------------------------

def home(request):
    """Home page with featured jobs and stats."""
    featured_jobs = Job.objects.filter(is_active=True).select_related(
        'recruiter', 'category'
    )[:6]
    total_jobs = Job.objects.filter(is_active=True).count()
    categories = JobCategory.objects.all()

    return render(request, 'jobs/home.html', {
        'featured_jobs': featured_jobs,
        'total_jobs': total_jobs,
        'categories': categories,
    })


def job_list(request):
    """
    Job listing page with search and filters.
    Supports filtering by keyword, location, job type, experience, category.
    """
    form = JobSearchForm(request.GET)
    jobs = Job.objects.filter(is_active=True).select_related('recruiter', 'category')

    if form.is_valid():
        q = form.cleaned_data.get('q')
        location = form.cleaned_data.get('location')
        job_type = form.cleaned_data.get('job_type')
        experience_level = form.cleaned_data.get('experience_level')
        category = form.cleaned_data.get('category')

        if q:
            jobs = jobs.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q) |
                Q(skills_required__icontains=q) |
                Q(recruiter__company_name__icontains=q)
            )
        if location:
            jobs = jobs.filter(location__icontains=location)
        if job_type:
            jobs = jobs.filter(job_type=job_type)
        if experience_level:
            jobs = jobs.filter(experience_level=experience_level)
        if category:
            jobs = jobs.filter(category=category)

    # Pagination — 10 jobs per page
    paginator = Paginator(jobs, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'jobs/job_list.html', {
        'page_obj': page_obj,
        'form': form,
        'total_count': jobs.count(),
    })


def job_detail(request, pk):
    """Detailed view of a single job posting."""
    job = get_object_or_404(Job, pk=pk)

    # Check if the logged-in seeker already applied
    already_applied = False
    if request.user.is_authenticated and request.user.is_seeker():
        already_applied = JobApplication.objects.filter(
            job=job, applicant=request.user
        ).exists()

    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'already_applied': already_applied,
    })


# ---------------------------------------------------------------------------
# Recruiter Views
# ---------------------------------------------------------------------------

@login_required
def post_job(request):
    """Recruiters can create a new job posting."""
    if not request.user.is_recruiter():
        messages.error(request, 'Only recruiters can post jobs.')
        return redirect('job_list')

    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            messages.success(request, f'Job "{job.title}" posted successfully!')
            return redirect('job_detail', pk=job.pk)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = JobPostForm()

    return render(request, 'jobs/post_job.html', {'form': form, 'action': 'Post'})


@login_required
def edit_job(request, pk):
    """Recruiters can edit their own job postings."""
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)

    if request.method == 'POST':
        form = JobPostForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('job_detail', pk=job.pk)
    else:
        form = JobPostForm(instance=job)

    return render(request, 'jobs/post_job.html', {'form': form, 'action': 'Update', 'job': job})


@login_required
def delete_job(request, pk):
    """Recruiters can delete their own jobs."""
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)

    if request.method == 'POST':
        job_title = job.title
        job.delete()
        messages.success(request, f'Job "{job_title}" has been deleted.')
        return redirect('recruiter_dashboard')

    return render(request, 'jobs/confirm_delete.html', {'job': job})


@login_required
def toggle_job_status(request, pk):
    """Recruiters can activate/deactivate job listings."""
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    job.is_active = not job.is_active
    job.save()
    status = 'activated' if job.is_active else 'deactivated'
    messages.success(request, f'Job "{job.title}" has been {status}.')
    return redirect('recruiter_dashboard')


@login_required
def view_applicants(request, pk):
    """Recruiters view all applicants for a specific job."""
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    applications = job.applications.select_related('applicant').order_by('-applied_at')

    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        applications = applications.filter(status=status_filter)

    return render(request, 'jobs/applicants.html', {
        'job': job,
        'applications': applications,
        'status_filter': status_filter,
        'STATUS_CHOICES': JobApplication.STATUS_CHOICES,
    })


@login_required
def update_application_status(request, pk):
    """Recruiters update the status of a specific application."""
    application = get_object_or_404(pk=pk, klass=JobApplication)

    # Verify recruiter owns this job
    if application.job.recruiter != request.user:
        messages.error(request, 'Permission denied.')
        return redirect('recruiter_dashboard')

    if request.method == 'POST':
        form = ApplicationStatusForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, f"Status updated to '{application.get_status_display()}'.")
            return redirect('view_applicants', pk=application.job.pk)
    else:
        form = ApplicationStatusForm(instance=application)

    return render(request, 'jobs/update_status.html', {
        'form': form,
        'application': application
    })


# ---------------------------------------------------------------------------
# Seeker Views
# ---------------------------------------------------------------------------

@login_required
def apply_job(request, pk):
    """Job Seekers apply to a job."""
    if not request.user.is_seeker():
        messages.error(request, 'Only job seekers can apply to jobs.')
        return redirect('job_detail', pk=pk)

    job = get_object_or_404(Job, pk=pk, is_active=True)

    # Check duplicate application
    if JobApplication.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('job_detail', pk=pk)

    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            # If seeker didn't upload resume, use profile resume
            if not application.resume_snapshot and request.user.resume:
                application.resume_snapshot = request.user.resume
            application.save()
            messages.success(request, f'Successfully applied to "{job.title}"!')
            return redirect('seeker_dashboard')
    else:
        form = JobApplicationForm()

    return render(request, 'jobs/apply_job.html', {'form': form, 'job': job})


@login_required
def withdraw_application(request, pk):
    """Seekers can withdraw a pending application."""
    application = get_object_or_404(JobApplication, pk=pk, applicant=request.user)

    if application.status not in ('pending',):
        messages.error(request, 'You can only withdraw pending applications.')
        return redirect('seeker_dashboard')

    if request.method == 'POST':
        application.status = 'withdrawn'
        application.save()
        messages.success(request, 'Application withdrawn.')

    return redirect('seeker_dashboard')
