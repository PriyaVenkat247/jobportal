# JobSpark — Django Job Portal

A full-stack Job Portal web application built with Django, SQLite, and Bootstrap 5.

---

## Project Structure

```
job_portal/
├── job_portal/              # Django project config
│   ├── settings.py          # All settings (DB, auth, static, etc.)
│   ├── urls.py              # Root URL routing
│   └── wsgi.py
├── accounts/                # Custom User model + auth views
│   ├── models.py            # User (seeker + recruiter roles)
│   ├── views.py             # Register, login, logout, dashboard, profile
│   ├── forms.py             # Registration + profile forms
│   ├── urls.py
│   └── admin.py
├── jobs/                    # Job posting and application logic
│   ├── models.py            # Job, JobApplication, JobCategory
│   ├── views.py             # List, detail, post, apply, manage applicants
│   ├── forms.py             # Job post, search, application forms
│   ├── urls.py
│   ├── admin.py
│   └── management/commands/
│       └── seed_data.py     # Sample data loader
├── templates/               # HTML templates (Django + Bootstrap)
│   ├── base.html            # Shared layout + navbar + footer
│   ├── accounts/            # login, register, dashboard, profile
│   └── jobs/                # home, list, detail, apply, post, applicants
├── static/css/style.css     # Custom CSS
├── media/                   # Uploaded files (resumes, profile pics)
└── db.sqlite3               # SQLite database (auto-created)
```

---

## Setup Instructions

### 1. Prerequisites
- Python 3.10+
- pip

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Install Dependencies
```bash
pip install django pillow
```

### 4. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Seed Sample Data
```bash
python manage.py seed_data
```
This creates:
- 3 recruiter accounts + 7 job listings
- 3 seeker accounts
- 1 admin superuser

### 6. Start the Server
```bash
python manage.py runserver
```
Visit: http://127.0.0.1:8000

---

## Test Credentials

| Role      | Username       | Password       |
|-----------|----------------|----------------|
| Admin     | admin          | Admin@123      |
| Seeker    | alice_dev      | Password@123   |
| Recruiter | techcorp_hr    | Password@123   |

Admin Panel: http://127.0.0.1:8000/admin/

---

## Features

### Job Seeker
- Register/login with resume upload
- Browse and search jobs (keyword, location, type, level)
- Apply with cover letter and resume
- Track application status (Pending, Shortlisted, Interview, Offered, Rejected)
- Withdraw pending applications
- Update profile and resume

### Recruiter/Employer
- Register with company details
- Post jobs with full details (salary, skills, deadline, type)
- Edit, deactivate, or delete job postings
- View all applicants per job
- Update application status with internal notes

### Admin Panel
- Full CRUD on users, jobs, categories, applications
- Bulk activate/deactivate jobs

---

## Tech Stack

| Layer     | Technology                        |
|-----------|-----------------------------------|
| Backend   | Python 3.x + Django 4.x           |
| Database  | SQLite (dev) / PostgreSQL (prod)  |
| Frontend  | HTML5 + Bootstrap 5 + Django Templates |
| Storage   | Local filesystem (media/)         |
| Icons     | Bootstrap Icons                   |
| Fonts     | Plus Jakarta Sans (Google Fonts)  |

---

## Switching to PostgreSQL

In `settings.py`, replace the DATABASES section:
```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "job_portal_db",
        "USER": "your_user",
        "PASSWORD": "your_password",
        "HOST": "localhost",
        "PORT": "5432",
    }
}
```
Then: `pip install psycopg2-binary` and re-run migrations.

---

## Production Checklist
- Set `DEBUG = False` in settings.py
- Set a real `SECRET_KEY` (use environment variable)
- Set `ALLOWED_HOSTS = ["yourdomain.com"]`
- Run `python manage.py collectstatic`
- Use Gunicorn + Nginx
- Use PostgreSQL
- Configure proper media file serving (AWS S3 recommended)
