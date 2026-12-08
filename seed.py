from getpass import getpass

from app import app
from extensions import db
from models import User, Job
from werkzeug.security import generate_password_hash

with app.app_context():

    print("===== NEXZORA DEMO DATA SETUP =====")

    employer = User.query.filter_by(
        email="demo@nexzora.com"
    ).first()

    if not employer:
        password = getpass("Enter demo employer password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            raise SystemExit

        employer = User(
            name="NEXZORA Demo Company",
            email="demo@nexzora.com",
            password=generate_password_hash(password),
            role="employer"
        )

        db.session.add(employer)
        db.session.commit()

    sample_jobs = [
        {
            "title": "Python Developer Intern",
            "company": "TechNova",
            "location": "Bangalore",
            "category": "Software Development",
            "job_type": "Internship",
            "salary": "₹15,000/month",
            "description": "Work on Python applications and backend development."
        },
        {
            "title": "Frontend Developer",
            "company": "PixelWorks",
            "location": "Hyderabad",
            "category": "Web Development",
            "job_type": "Full-time",
            "salary": "₹4-6 LPA",
            "description": "Build modern websites using HTML, CSS and JavaScript."
        },
        {
            "title": "Data Analyst Intern",
            "company": "DataSphere",
            "location": "Chennai",
            "category": "Data Analytics",
            "job_type": "Internship",
            "salary": "₹12,000/month",
            "description": "Analyze datasets and prepare useful business insights."
        }
    ]

    for item in sample_jobs:
        existing = Job.query.filter_by(
            title=item["title"],
            company=item["company"]
        ).first()

        if not existing:
            job = Job(**item, employer_id=employer.id)
            db.session.add(job)

    db.session.commit()

    print("Sample jobs added successfully!")
