
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from models import User
from extensions import db


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# =====================================
# JOB SEEKER / EMPLOYER REGISTRATION
# =====================================

@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")

        if not name or not email or not password:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("auth.register"))

        if role not in ["job_seeker", "employer"]:
            flash("Please select a valid account type.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("An account with this email already exists.", "error")
            return redirect(url_for("auth.register"))

        hashed_password = generate_password_hash(password)

        new_user = User(
            name=name,
            email=email,
            password=hashed_password,
            role=role,
            is_active=True
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


# =====================================
# USER LOGIN
# =====================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            if not user.is_active:
                flash(
                    "Your account has been suspended. Please contact the administrator.",
                    "error"
                )
                return redirect(url_for("auth.login"))

            session.clear()

            session["user_id"] = user.id
            session["user_name"] = user.name
            session["user_role"] = user.role

            flash("Welcome back to NEXZORA!", "success")

            return redirect(url_for("dashboard.index"))

        flash("Invalid email or password.", "error")
        return redirect(url_for("auth.login"))

    return render_template("login.html")


# =====================================
# USER LOGOUT
# =====================================

@auth_bp.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("home"))
