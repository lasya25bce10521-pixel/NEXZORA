
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session, abort
)
from sqlalchemy import or_

from models import Job, Application, SavedJob, User
from extensions import db

jobs_bp = Blueprint("jobs", __name__, url_prefix="/jobs")


# =====================================
# CHECK ACCOUNT STATUS
# =====================================

def check_active_account():

    user_id = session.get("user_id")

    if not user_id:
        return True

    user = db.session.get(User, user_id)

    if not user or not user.is_active:

        session.clear()

        flash(
            "Your account is suspended or unavailable. Please contact the administrator.",
            "error"
        )

        return False

    return True


# =====================================
# DISPLAY AND FILTER JOBS
# =====================================

@jobs_bp.route("/")
def list_jobs():

    if not check_active_account():
        return redirect(url_for("auth.login"))

    search = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    company = request.args.get("company", "").strip()
    category = request.args.get("category", "").strip()

    query = Job.query.filter_by(status="active")

    if search:
        query = query.filter(
            or_(
                Job.title.ilike(f"%{search}%"),
                Job.company.ilike(f"%{search}%"),
                Job.category.ilike(f"%{search}%")
            )
        )

    if location:
        query = query.filter(
            Job.location.ilike(f"%{location}%")
        )

    if company:
        query = query.filter(
            Job.company.ilike(f"%{company}%")
        )

    if category:
        query = query.filter(
            Job.category.ilike(f"%{category}%")
        )

    jobs = query.order_by(Job.created_at.desc()).all()

    return render_template(
        "jobs.html",
        jobs=jobs,
        search=search,
        location=location,
        company=company,
        category=category
    )


# =====================================
# JOB DETAILS
# =====================================

@jobs_bp.route("/<int:job_id>")
def job_details(job_id):

    if not check_active_account():
        return redirect(url_for("auth.login"))

    job = Job.query.filter_by(
        id=job_id,
        status="active"
    ).first_or_404()

    return render_template("job_details.html", job=job)


# =====================================
# APPLY FOR A JOB
# =====================================

@jobs_bp.route("/<int:job_id>/apply", methods=["POST"])
def apply_job(job_id):

    if not check_active_account():
        return redirect(url_for("auth.login"))

    if "user_id" not in session:
        flash("Please login before applying.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "job_seeker":
        flash("Only job seekers can apply for jobs.", "error")
        return redirect(url_for("jobs.job_details", job_id=job_id))

    job = Job.query.filter_by(
        id=job_id,
        status="active"
    ).first_or_404()

    existing_application = Application.query.filter_by(
        applicant_id=session["user_id"],
        job_id=job.id
    ).first()

    if existing_application:
        flash("You have already applied for this job.", "error")
        return redirect(url_for("jobs.job_details", job_id=job.id))

    cover_letter = request.form.get("cover_letter", "").strip()

    application = Application(
        applicant_id=session["user_id"],
        job_id=job.id,
        cover_letter=cover_letter
    )

    db.session.add(application)
    db.session.commit()

    flash("Your application has been submitted successfully!", "success")

    return redirect(url_for("dashboard.index"))


# =====================================
# SAVE OR REMOVE A JOB
# =====================================

@jobs_bp.route("/<int:job_id>/save", methods=["POST"])
def save_job(job_id):

    if not check_active_account():
        return redirect(url_for("auth.login"))

    if "user_id" not in session:
        flash("Please login to save jobs.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "job_seeker":
        flash("Only job seekers can save jobs.", "error")
        return redirect(url_for("jobs.list_jobs"))

    job = Job.query.filter_by(
        id=job_id,
        status="active"
    ).first_or_404()

    existing_saved_job = SavedJob.query.filter_by(
        user_id=session["user_id"],
        job_id=job.id
    ).first()

    if existing_saved_job:

        db.session.delete(existing_saved_job)
        db.session.commit()

        flash("Job removed from your saved jobs.", "success")

    else:

        saved_job = SavedJob(
            user_id=session["user_id"],
            job_id=job.id
        )

        db.session.add(saved_job)
        db.session.commit()

        flash("Job saved successfully!", "success")

    return redirect(
        request.referrer or url_for("jobs.list_jobs")
    )
