
from getpass import getpass

from app import app
from models import User
from extensions import db
from werkzeug.security import generate_password_hash


with app.app_context():

    print("===== NEXZORA ADMIN ACCOUNT SETUP =====")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()
    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not name or not email or not password:
        print("All fields are required.")

    elif len(password) < 8:
        print("Password must contain at least 8 characters.")

    elif password != confirm_password:
        print("Passwords do not match.")

    elif User.query.filter_by(email=email).first():
        print("This email already exists. Choose a new email.")

    else:
        admin = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role="admin"
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin account created successfully!")
