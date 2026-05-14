"""
jobs/urls.py
URL patterns for job-related views.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.job_list, name='job_list'),
    path('<int:pk>/', views.job_detail, name='job_detail'),
    path('post/', views.post_job, name='post_job'),
    path('<int:pk>/edit/', views.edit_job, name='edit_job'),
    path('<int:pk>/delete/', views.delete_job, name='delete_job'),
    path('<int:pk>/toggle/', views.toggle_job_status, name='toggle_job_status'),
    path('<int:pk>/apply/', views.apply_job, name='apply_job'),
    path('<int:pk>/applicants/', views.view_applicants, name='view_applicants'),
    path('application/<int:pk>/status/', views.update_application_status, name='update_application_status'),
    path('application/<int:pk>/withdraw/', views.withdraw_application, name='withdraw_application'),
]
