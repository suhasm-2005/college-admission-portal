from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(15))
    course = db.Column(db.String(100), nullable=False)
    application_status = db.Column(db.String(20), default="Pending")
    rejection_reason = db.Column(db.Text, nullable=True)
    document_names = db.Column(db.Text, nullable=True)
    fee_status = db.Column(db.String(20), default="Unpaid")
    fee_amount_paid = db.Column(db.Integer, default=0)
    fee_paid_on = db.Column(db.DateTime, nullable=True)
    hostel_status = db.Column(db.String(20), default="Not Applied")
    hostel_type = db.Column(db.String(50), nullable=True)
    hostel_fee_amount_paid = db.Column(db.Integer, default=0)
    hostel_applied_on = db.Column(db.DateTime, nullable=True)
    hostel_fee_paid_on = db.Column(db.DateTime, nullable=True)
    application_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Student {self.full_name}>"
