
from flask import (
    Blueprint, render_template, session,
    redirect, url_for, flash, request
)

from models import User, Job, Application, SavedJob
from extensions import db


dashboard_bp = Blueprint(
    "dashboard",
    __name__,
    url_prefix="/dashboard"
)


# =====================================
# CHECK ACCOUNT ACCESS
# =====================================

@dashboard_bp.before_request
def check_dashboard_access():

    if "user_id" not in session:
        flash("Please login to access your dashboard.", "error")
        return redirect(url_for("auth.login"))

    user = db.session.get(User, session["user_id"])

    if not user or not user.is_active:
        session.clear()
        flash("Your account is inactive or unavailable.", "error")
        return redirect(url_for("auth.login"))


# =====================================
# MAIN DASHBOARD
# =====================================

@dashboard_bp.route("/")
def index():

    user = db.session.get(User, session["user_id"])

    if user.role == "job_seeker":

        applications = Application.query.filter_by(
            applicant_id=user.id
        ).order_by(Application.applied_at.desc()).all()

        saved_jobs = SavedJob.query.filter_by(
            user_id=user.id
        ).order_by(SavedJob.saved_at.desc()).all()

        return render_template(
            "seeker_dashboard.html",
            user=user,
            applications=applications,
            saved_jobs=saved_jobs
        )

    elif user.role == "employer":

        jobs = Job.query.filter_by(
            employer_id=user.id
        ).order_by(Job.created_at.desc()).all()

        applications = Application.query.join(
            Job,
            Application.job_id == Job.id
        ).filter(
            Job.employer_id == user.id
        ).order_by(
            Application.applied_at.desc()
        ).all()

        return render_template(
            "employer_dashboard.html",
            user=user,
            jobs=jobs,
            applications=applications
        )

    elif user.role == "admin":

        users = User.query.order_by(
            User.created_at.desc()
        ).all()

        jobs = Job.query.order_by(
            Job.created_at.desc()
        ).all()

        applications = Application.query.order_by(
            Application.applied_at.desc()
        ).all()

        users_count = User.query.count()
        jobs_count = Job.query.count()
        applications_count = Application.query.count()

        return render_template(
            "admin_dashboard.html",
            user=user,
            users=users,
            jobs=jobs,
            applications=applications,
            users_count=users_count,
            jobs_count=jobs_count,
            applications_count=applications_count
        )

    return redirect(url_for("home"))


# =====================================
# POST A NEW JOB
# =====================================

@dashboard_bp.route("/post-job", methods=["GET", "POST"])
def post_job():

    user = db.session.get(User, session["user_id"])

    if user.role != "employer":
        flash("Only employers can post jobs.", "error")
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        company = request.form.get("company", "").strip()
        location = request.form.get("location", "").strip()
        category = request.form.get("category", "").strip()
        job_type = request.form.get("job_type", "").strip()
        salary = request.form.get("salary", "").strip()
        description = request.form.get("description", "").strip()
        requirements = request.form.get("requirements", "").strip()

        if not all([
            title, company, location, category,
            job_type, description, requirements
        ]):
            flash("Please complete all required fields.", "error")
            return redirect(url_for("dashboard.post_job"))

        new_job = Job(
            title=title,
            company=company,
            location=location,
            category=category,
            job_type=job_type,
            salary=salary,
            description=description,
            requirements=requirements,
            employer_id=user.id,
            status="active"
        )

        db.session.add(new_job)
        db.session.commit()

        flash("Your job has been published successfully!", "success")
        return redirect(url_for("dashboard.index"))

    return render_template("post_job.html")


# =====================================
# UPDATE APPLICATION STATUS
# =====================================

@dashboard_bp.route(
    "/application/<int:application_id>/status",
    methods=["POST"]
)
def update_application_status(application_id):

    user = db.session.get(User, session["user_id"])

    if user.role != "employer":
        flash("Only employers can update application statuses.", "error")
        return redirect(url_for("dashboard.index"))

    application = db.session.get(Application, application_id)

    if not application:
        flash("Application not found.", "error")
        return redirect(url_for("dashboard.index"))

    job = db.session.get(Job, application.job_id)

    if not job or job.employer_id != user.id:
        flash("You are not authorized to update this application.", "error")
        return redirect(url_for("dashboard.index"))

    new_status = request.form.get("status", "").strip()

    allowed_statuses = [
        "Pending",
        "Shortlisted",
        "Interview",
        "Rejected"
    ]

    if new_status not in allowed_statuses:
        flash("Invalid application status.", "error")
        return redirect(url_for("dashboard.index"))

    application.status = new_status
    db.session.commit()

    flash("Application status updated successfully!", "success")
    return redirect(url_for("dashboard.index"))


# =====================================
# EDIT AN EXISTING JOB
# =====================================

@dashboard_bp.route(
    "/edit-job/<int:job_id>",
    methods=["GET", "POST"]
)
def edit_job(job_id):

    user = db.session.get(User, session["user_id"])

    if user.role != "employer":
        flash("Only employers can edit jobs.", "error")
        return redirect(url_for("dashboard.index"))

    job = Job.query.filter_by(
        id=job_id,
        employer_id=user.id
    ).first_or_404()

    if request.method == "POST":

        job.title = request.form.get("title", "").strip()
        job.company = request.form.get("company", "").strip()
        job.location = request.form.get("location", "").strip()
        job.category = request.form.get("category", "").strip()
        job.job_type = request.form.get("job_type", "").strip()
        job.salary = request.form.get("salary", "").strip()
        job.description = request.form.get("description", "").strip()
        job.requirements = request.form.get("requirements", "").strip()

        if not all([
            job.title, job.company, job.location,
            job.category, job.job_type,
            job.description, job.requirements
        ]):
            flash("Please complete all required fields.", "error")
            return redirect(
                url_for("dashboard.edit_job", job_id=job.id)
            )

        db.session.commit()

        flash("Job updated successfully!", "success")
        return redirect(url_for("dashboard.index"))

    return render_template("edit_job.html", job=job)


# =====================================
# DELETE AN EMPLOYER JOB
# =====================================

@dashboard_bp.route(
    "/delete-job/<int:job_id>",
    methods=["POST"]
)
def delete_job(job_id):

    user = db.session.get(User, session["user_id"])

    if user.role != "employer":
        flash("Only employers can delete jobs.", "error")
        return redirect(url_for("dashboard.index"))

    job = Job.query.filter_by(
        id=job_id,
        employer_id=user.id
    ).first_or_404()

    Application.query.filter_by(
        job_id=job.id
    ).delete()

    SavedJob.query.filter_by(
        job_id=job.id
    ).delete()

    db.session.delete(job)
    db.session.commit()

    flash("Job deleted successfully!", "success")
    return redirect(url_for("dashboard.index"))


# =====================================
# ADMIN: CLOSE OR REACTIVATE A JOB
# =====================================

@dashboard_bp.route(
    "/admin/job/<int:job_id>/toggle",
    methods=["POST"]
)
def admin_toggle_job(job_id):

    user = db.session.get(User, session["user_id"])

    if user.role != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("dashboard.index"))

    job = db.session.get(Job, job_id)

    if not job:
        flash("Job not found.", "error")
        return redirect(url_for("dashboard.index"))

    if job.status == "active":
        job.status = "closed"
        flash("Job listing closed successfully.", "success")
    else:
        job.status = "active"
        flash("Job listing reactivated successfully.", "success")

    db.session.commit()
    return redirect(url_for("dashboard.index"))


# =====================================
# ADMIN: DELETE A JOB
# =====================================

@dashboard_bp.route(
    "/admin/job/<int:job_id>/delete",
    methods=["POST"]
)
def admin_delete_job(job_id):

    user = db.session.get(User, session["user_id"])

    if user.role != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("dashboard.index"))

    job = db.session.get(Job, job_id)

    if not job:
        flash("Job not found.", "error")
        return redirect(url_for("dashboard.index"))

    Application.query.filter_by(
        job_id=job.id
    ).delete()

    SavedJob.query.filter_by(
        job_id=job.id
    ).delete()

    db.session.delete(job)
    db.session.commit()

    flash("Job listing deleted successfully!", "success")
    return redirect(url_for("dashboard.index"))


# =====================================
# ADMIN: SUSPEND OR ACTIVATE USER
# =====================================

@dashboard_bp.route(
    "/admin/user/<int:user_id>/toggle",
    methods=["POST"]
)
def admin_toggle_user(user_id):

    admin = db.session.get(User, session["user_id"])

    if not admin or admin.role != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("dashboard.index"))

    target_user = db.session.get(User, user_id)

    if not target_user:
        flash("User not found.", "error")
        return redirect(url_for("dashboard.index"))

    if target_user.id == admin.id:
        flash("You cannot suspend your own admin account.", "error")
        return redirect(url_for("dashboard.index"))

    if target_user.role == "admin":
        flash("Admin accounts cannot be suspended here.", "error")
        return redirect(url_for("dashboard.index"))

    target_user.is_active = not target_user.is_active

    db.session.commit()

    if target_user.is_active:
        flash(
            f"{target_user.name}'s account has been activated.",
            "success"
        )
    else:
        flash(
            f"{target_user.name}'s account has been suspended.",
            "success"
        )

    return redirect(url_for("dashboard.index"))
