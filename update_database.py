from sqlalchemy import inspect, text
from app import app
from extensions import db

with app.app_context():

    inspector = inspect(db.engine)

    columns = [
        column["name"]
        for column in inspector.get_columns("users")
    ]

    if "is_active" not in columns:

        db.session.execute(
            text(
                "ALTER TABLE users "
                "ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1"
            )
        )

        db.session.commit()

        print("Database updated successfully!")

    else:

        print("The is_active column already exists.")