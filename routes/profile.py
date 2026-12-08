
import os
import uuid

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session, current_app
)
from werkzeug.utils import secure_filename

from models import User
from extensions import db


profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
RESUME_EXTENSIONS = {"pdf", "doc", "docx"}


# =====================================
# ACCOUNT ACCESS CHECK
# =====================================

def get_active_user():

    if "user_id" not in session:
        return None

    user = db.session.get(User, session["user_id"])

    if not user or not user.is_active:

        session.clear()

        flash(
            "Your account is suspended or unavailable. Please contact the administrator.",
            "error"
        )

        return None

    return user


# =====================================
# SAVE UPLOADED FILES
# =====================================

def save_upload(file, folder, allowed_extensions):

    if not file or not file.filename:
        return None

    filename = secure_filename(file.filename)

    if "." not in filename:
        return None

    extension = filename.rsplit(".", 1)[1].lower()

    if extension not in allowed_extensions:
        return None

    upload_folder = os.path.join(
        current_app.static_folder, "uploads", folder
    )

    os.makedirs(upload_folder, exist_ok=True)

    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    file.save(os.path.join(upload_folder, unique_filename))

    return f"uploads/{folder}/{unique_filename}"


# =====================================
# EDIT PROFILE
# =====================================

@profile_bp.route("/", methods=["GET", "POST"])
def edit_profile():

    user = get_active_user()

    if not user:

        if "user_id" in session:
            session.clear()

        flash("Please login to access your profile.", "error")

        return redirect(url_for("auth.login"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        location = request.form.get("location", "").strip()

        if not name or not email:
            flash("Name and email are required.", "error")
            return redirect(url_for("profile.edit_profile"))

        existing_user = User.query.filter(
            User.email == email,
            User.id != user.id
        ).first()

        if existing_user:
            flash("This email is already registered.", "error")
            return redirect(url_for("profile.edit_profile"))

        profile_picture = request.files.get("profile_image")
        resume_file = request.files.get("resume")

        if profile_picture and profile_picture.filename:

            saved_image = save_upload(
                profile_picture,
                "profile_pictures",
                IMAGE_EXTENSIONS
            )

            if not saved_image:
                flash(
                    "Use PNG, JPG, JPEG or WEBP for your picture.",
                    "error"
                )
                return redirect(url_for("profile.edit_profile"))

            user.profile_image = saved_image

        if resume_file and resume_file.filename:

            saved_resume = save_upload(
                resume_file,
                "resumes",
                RESUME_EXTENSIONS
            )

            if not saved_resume:
                flash(
                    "Use PDF, DOC or DOCX for your resume.",
                    "error"
                )
                return redirect(url_for("profile.edit_profile"))

            user.resume = saved_resume

        user.name = name
        user.email = email
        user.phone = phone
        user.location = location

        session["user_name"] = user.name

        db.session.commit()

        flash("Your profile was updated successfully!", "success")

        return redirect(url_for("profile.edit_profile"))

    return render_template("profile.html", user=user)
