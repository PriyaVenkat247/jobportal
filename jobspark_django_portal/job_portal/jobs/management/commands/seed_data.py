"""
Management command: seed_data
Run with: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from jobs.models import Job, JobCategory
from django.utils.text import slugify

User = get_user_model()

class Command(BaseCommand):
    help = "Seed database with sample data"

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding sample data...")

        cats = {}
        for name in ["Engineering","Design","Marketing","Data Science","Product","Finance"]:
            c, _ = JobCategory.objects.get_or_create(name=name, defaults={"slug": slugify(name)})
            cats[name] = c

        r_data = [
            dict(username="techcorp_hr", first_name="Priya", last_name="Sharma", email="hr@techcorp.in", company_name="TechCorp India", location="Bangalore"),
            dict(username="startupx_hr", first_name="Rahul", last_name="Mehta", email="talent@startupx.io", company_name="StartupX", location="Mumbai"),
            dict(username="globalsoft_hr", first_name="Ananya", last_name="Iyer", email="careers@globalsoft.com", company_name="GlobalSoft", location="Hyderabad"),
        ]
        recs = []
        for d in r_data:
            u, created = User.objects.get_or_create(username=d["username"], defaults={**d,"role":"recruiter","company_description":"Leading tech firm."})
            if created: u.set_password("Password@123"); u.save()
            recs.append(u)

        s_data = [
            dict(username="alice_dev", first_name="Alice", last_name="Johnson", email="alice@email.com", skills="Python, Django, PostgreSQL", experience_years=3),
            dict(username="bob_design", first_name="Bob", last_name="Kumar", email="bob@email.com", skills="Figma, UI/UX, Sketch", experience_years=2),
            dict(username="carol_data", first_name="Carol", last_name="Singh", email="carol@email.com", skills="Python, ML, TensorFlow", experience_years=4),
        ]
        for d in s_data:
            u, created = User.objects.get_or_create(username=d["username"], defaults={**d,"role":"seeker","location":"India"})
            if created: u.set_password("Password@123"); u.save()

        jobs_data = [
            dict(title="Senior Django Backend Engineer", recruiter=recs[0], category=cats["Engineering"], description="Build scalable APIs for our SaaS platform.\n\nWork closely with product and frontend teams.", requirements="5+ years Python\nDjango and DRF\nPostgreSQL, Redis\nDocker and CI/CD", skills_required="Python, Django, DRF, PostgreSQL, Redis, Docker", job_type="full_time", experience_level="senior", location="Bangalore", salary_min=1800000, salary_max=2800000),
            dict(title="UI/UX Designer", recruiter=recs[1], category=cats["Design"], description="Shape the experience of millions of users.\n\nOwn end-to-end design from wireframes to prototypes.", requirements="3+ years product design\nFigma proficiency\nStrong portfolio\nDesign systems", skills_required="Figma, UI/UX, Prototyping, Design Systems, User Research", job_type="full_time", experience_level="mid", location="Mumbai", salary_min=1200000, salary_max=1800000),
            dict(title="Data Scientist NLP", recruiter=recs[2], category=cats["Data Science"], description="Build NLP models for document intelligence.\n\nFine-tune LLMs and build information extraction pipelines.", requirements="MS or PhD preferred\nPyTorch or TensorFlow\nTransformer architectures\nStrong Python", skills_required="Python, NLP, PyTorch, HuggingFace, SQL, ML", job_type="full_time", experience_level="mid", location="Hyderabad", salary_min=2000000, salary_max=3500000),
            dict(title="React Frontend Developer", recruiter=recs[0], category=cats["Engineering"], description="Build fast, beautiful interfaces.\n\nCollaborate with designers and backend engineers.", requirements="3+ years React\nTypeScript\nState management\nJest/RTL", skills_required="React, TypeScript, Redux, CSS, Jest", job_type="full_time", experience_level="mid", location="Remote", is_remote=True, salary_min=1400000, salary_max=2200000),
            dict(title="Digital Marketing Manager", recruiter=recs[1], category=cats["Marketing"], description="Lead digital marketing across SEO, ads, content.\n\nOwn the funnel and drive measurable growth.", requirements="5+ years digital marketing\nGoogle and Meta Ads\nSEO/SEM expertise\nAnalytics", skills_required="SEO, Google Ads, Meta Ads, Content Marketing, Analytics", job_type="full_time", experience_level="senior", location="Mumbai", salary_min=1000000, salary_max=1600000),
            dict(title="DevOps Engineer", recruiter=recs[2], category=cats["Engineering"], description="Build and maintain cloud infrastructure on AWS.\n\nCI/CD, monitoring, and 99.9% uptime.", requirements="3+ years DevOps\nAWS\nKubernetes and Terraform\nLinux", skills_required="AWS, Kubernetes, Docker, Terraform, CI/CD, Linux", job_type="full_time", experience_level="mid", location="Hyderabad", salary_min=1600000, salary_max=2400000),
            dict(title="Python Internship Backend", recruiter=recs[0], category=cats["Engineering"], description="6-month paid internship.\n\nContribute to real features under senior mentorship.", requirements="Pursuing B.Tech CS\nBasic Python\nWeb development awareness", skills_required="Python, Django basics, Git, SQL", job_type="internship", experience_level="entry", location="Bangalore", salary_min=25000, salary_max=40000),
        ]
        count = 0
        for d in jobs_data:
            is_remote = d.pop("is_remote", False)
            j, c = Job.objects.get_or_create(title=d["title"], recruiter=d["recruiter"], defaults={**d,"is_remote":is_remote})
            if c: count += 1
        self.stdout.write(f"  {count} jobs created")

        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(username="admin", email="admin@jobspark.com", password="Admin@123", role="recruiter", first_name="Admin", last_name="User")
            self.stdout.write("  Superuser created: admin / Admin@123")

        self.stdout.write(self.style.SUCCESS("\nDone! Login credentials:"))
        self.stdout.write("  Admin:      admin / Admin@123")
        self.stdout.write("  Seeker:     alice_dev / Password@123")
        self.stdout.write("  Recruiter:  techcorp_hr / Password@123")
