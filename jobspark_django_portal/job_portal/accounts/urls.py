"""
accounts/urls.py
URL patterns for all authentication and account management views.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('register/seeker/', views.register_seeker, name='register_seeker'),
    path('register/recruiter/', views.register_recruiter, name='register_recruiter'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/seeker/', views.seeker_dashboard, name='seeker_dashboard'),
    path('dashboard/recruiter/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('profile/', views.profile_view, name='profile'),
]
