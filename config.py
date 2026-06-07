import os


class Config:
    SECRET_KEY = "your-secret-key-change-this-in-production"
    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

    # Better database path
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(
        BASE_DIR, "instance", "admissions.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
