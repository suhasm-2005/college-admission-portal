import os
import re
from datetime import datetime
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from sqlalchemy import inspect, text
from werkzeug.utils import secure_filename

from config import Config
from models import Student, db

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

db.init_app(app)

ALLOWED_DOCUMENT_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}
DOCUMENT_FIELDS = {
    "photo": "Passport photo",
    "id_proof": "Government ID proof",
    "marksheet": "Latest marksheet",
}

HOSTEL_OPTIONS = {
    "Standard Hostel": {
        "fee": "Rs. 72,000 / year",
        "fee_amount": 72000,
        "features": "Shared room, mess, Wi-Fi study area, laundry access, and medical support.",
    },
    "Premium Hostel": {
        "fee": "Rs. 92,000 / year",
        "fee_amount": 92000,
        "features": "Two-sharing room, attached washroom, mess, Wi-Fi, laundry access, and priority maintenance.",
    },
}

COURSE_CATALOG = {
    "B.Tech Computer Science": {
        "fee": "Rs. 95,000 / year",
        "fee_amount": 95000,
        "start_date": "01 Aug 2026",
        "end_date": "31 May 2030",
        "subjects": [
            ["Engineering Mathematics I", "Programming in C", "Digital Logic", "Engineering Physics", "Communication Skills"],
            ["Engineering Mathematics II", "Data Structures", "Computer Organization", "Environmental Studies", "Python Programming"],
            ["Discrete Mathematics", "Database Management Systems", "Operating Systems", "Object Oriented Programming", "Software Engineering"],
            ["Design and Analysis of Algorithms", "Computer Networks", "Web Technologies", "Microprocessors", "Probability and Statistics"],
            ["Artificial Intelligence", "Compiler Design", "Cloud Computing", "Mobile App Development", "Open Elective I"],
            ["Machine Learning", "Information Security", "Distributed Systems", "Data Analytics", "Open Elective II"],
            ["Big Data Engineering", "DevOps", "Major Project Phase I", "Professional Ethics", "Internship Seminar"],
            ["Major Project Phase II", "Entrepreneurship", "Industry Certification", "Comprehensive Viva", "Placement Training"],
        ],
    },
    "B.Tech Mechanical": {
        "fee": "Rs. 95,000 / year",
        "fee_amount": 95000,
        "start_date": "01 Aug 2026",
        "end_date": "31 May 2030",
        "subjects": [
            ["Engineering Mathematics I", "Engineering Mechanics", "Engineering Graphics", "Physics", "Workshop Practice"],
            ["Engineering Mathematics II", "Material Science", "Basic Thermodynamics", "Manufacturing Processes", "Electrical Technology"],
            ["Fluid Mechanics", "Strength of Materials", "Kinematics of Machines", "Machine Drawing", "Numerical Methods"],
            ["Dynamics of Machines", "Heat Transfer", "Production Technology", "Metrology", "Industrial Engineering"],
            ["Design of Machine Elements", "IC Engines", "CAD/CAM", "Operations Research", "Open Elective I"],
            ["Refrigeration and Air Conditioning", "Robotics", "Finite Element Methods", "Mechatronics", "Open Elective II"],
            ["Automobile Engineering", "Power Plant Engineering", "Project Phase I", "Quality Control", "Internship Seminar"],
            ["Project Phase II", "Entrepreneurship", "Industrial Safety", "Comprehensive Viva", "Placement Training"],
        ],
    },
    "B.Tech Civil": {
        "fee": "Rs. 95,000 / year",
        "fee_amount": 95000,
        "start_date": "01 Aug 2026",
        "end_date": "31 May 2030",
        "subjects": [
            ["Engineering Mathematics I", "Engineering Mechanics", "Engineering Drawing", "Surveying I", "Building Materials"],
            ["Engineering Mathematics II", "Surveying II", "Fluid Mechanics", "Construction Technology", "Environmental Studies"],
            ["Strength of Materials", "Concrete Technology", "Geotechnical Engineering I", "Transportation Engineering I", "Structural Analysis I"],
            ["Structural Analysis II", "Hydrology", "Geotechnical Engineering II", "Transportation Engineering II", "Estimation and Costing"],
            ["Design of RCC Structures", "Water Resources Engineering", "Environmental Engineering I", "Construction Management", "Open Elective I"],
            ["Design of Steel Structures", "Environmental Engineering II", "Remote Sensing", "Foundation Engineering", "Open Elective II"],
            ["Bridge Engineering", "Urban Planning", "Project Phase I", "Quantity Surveying", "Internship Seminar"],
            ["Project Phase II", "Disaster Management", "Professional Practice", "Comprehensive Viva", "Placement Training"],
        ],
    },
    "BBA": {
        "fee": "Rs. 58,000 / year",
        "fee_amount": 58000,
        "start_date": "15 Jul 2026",
        "end_date": "30 Apr 2029",
        "subjects": [
            ["Principles of Management", "Business Communication", "Financial Accounting", "Business Mathematics", "Computer Applications"],
            ["Organizational Behaviour", "Business Economics", "Cost Accounting", "Marketing Management", "Business Statistics"],
            ["Human Resource Management", "Financial Management", "Business Law", "Operations Management", "Research Methodology"],
            ["Consumer Behaviour", "Entrepreneurship", "Taxation Basics", "Management Information Systems", "Elective I"],
            ["Strategic Management", "International Business", "Project Management", "Retail Management", "Elective II"],
            ["Business Analytics", "Internship Project", "Corporate Governance", "Digital Marketing", "Comprehensive Viva"],
        ],
    },
    "BCA": {
        "fee": "Rs. 58,000 / year",
        "fee_amount": 58000,
        "start_date": "15 Jul 2026",
        "end_date": "30 Apr 2029",
        "subjects": [
            ["Computer Fundamentals", "Programming in C", "Mathematics I", "Digital Electronics", "Communication Skills"],
            ["Data Structures", "Object Oriented Programming", "Mathematics II", "Database Basics", "Web Design"],
            ["Operating Systems", "DBMS", "Java Programming", "Computer Networks", "Software Engineering"],
            ["Python Programming", "Web Application Development", "Linux Administration", "Data Analytics", "Elective I"],
            ["Mobile App Development", "Cloud Computing", "Information Security", "AI Basics", "Elective II"],
            ["Major Project", "Internship", "Entrepreneurship", "Professional Ethics", "Comprehensive Viva"],
        ],
    },
    "MBA": {
        "fee": "Rs. 1,20,000 / year",
        "fee_amount": 120000,
        "start_date": "01 Aug 2026",
        "end_date": "30 Apr 2028",
        "subjects": [
            ["Management Principles", "Managerial Economics", "Accounting for Managers", "Business Statistics", "Organizational Behaviour"],
            ["Marketing Management", "Financial Management", "Human Resource Management", "Operations Management", "Business Research"],
            ["Strategic Management", "Business Analytics", "Specialization I", "Specialization II", "Summer Internship"],
            ["International Business", "Entrepreneurship", "Specialization III", "Capstone Project", "Comprehensive Viva"],
        ],
    },
}


def ensure_student_schema():
    inspector = inspect(db.engine)
    columns = {column["name"] for column in inspector.get_columns("student")}

    if "rejection_reason" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN rejection_reason TEXT"))
    if "document_names" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN document_names TEXT"))
    if "fee_status" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN fee_status VARCHAR(20) DEFAULT 'Unpaid'"))
    if "fee_amount_paid" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN fee_amount_paid INTEGER DEFAULT 0"))
    if "fee_paid_on" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN fee_paid_on DATETIME"))
    if "hostel_status" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN hostel_status VARCHAR(20) DEFAULT 'Not Applied'"))
    if "hostel_type" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN hostel_type VARCHAR(50)"))
    if "hostel_fee_amount_paid" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN hostel_fee_amount_paid INTEGER DEFAULT 0"))
    if "hostel_applied_on" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN hostel_applied_on DATETIME"))
    if "hostel_fee_paid_on" not in columns:
        db.session.execute(text("ALTER TABLE student ADD COLUMN hostel_fee_paid_on DATETIME"))
    db.session.commit()


with app.app_context():
    db.create_all()
    ensure_student_schema()
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def admin_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please login as admin to continue.", "danger")
            return redirect(url_for("admin_login"))
        return view_func(*args, **kwargs)

    return wrapped_view


def is_valid_name(full_name):
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z .'-]{2,98}", full_name))


def is_valid_email(email):
    return bool(re.fullmatch(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email))


def allowed_document(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_DOCUMENT_EXTENSIONS


def document_list(student):
    if not student.document_names:
        return []
    return [document for document in student.document_names.split("|") if document]


def format_rupees(amount):
    return f"Rs. {amount:,}"


def fee_summary(student):
    course_info = COURSE_CATALOG.get(student.course, {})
    total_fee = course_info.get("fee_amount", 0)
    paid_amount = student.fee_amount_paid or 0
    if student.fee_status == "Paid" and paid_amount == 0:
        paid_amount = total_fee
    balance = max(total_fee - paid_amount, 0)
    progress = int((paid_amount / total_fee) * 100) if total_fee else 0
    return {
        "total": total_fee,
        "paid": paid_amount,
        "balance": balance,
        "progress": min(progress, 100),
        "total_label": format_rupees(total_fee),
        "paid_label": format_rupees(paid_amount),
        "balance_label": format_rupees(balance),
    }


def hostel_summary(student):
    hostel_info = HOSTEL_OPTIONS.get(student.hostel_type, {})
    total_fee = hostel_info.get("fee_amount", 0)
    paid_amount = student.hostel_fee_amount_paid or 0
    balance = max(total_fee - paid_amount, 0)
    progress = int((paid_amount / total_fee) * 100) if total_fee else 0
    return {
        "total": total_fee,
        "paid": paid_amount,
        "balance": balance,
        "progress": min(progress, 100),
        "total_label": format_rupees(total_fee),
        "paid_label": format_rupees(paid_amount),
        "balance_label": format_rupees(balance),
    }


@app.route("/")
def home():
    total_applications = Student.query.count()
    approved_applications = Student.query.filter_by(application_status="Approved").count()
    pending_applications = Student.query.filter_by(application_status="Pending").count()

    return render_template(
        "index.html",
        total_applications=total_applications,
        approved_applications=approved_applications,
        pending_applications=pending_applications,
    )


@app.route("/apply", methods=["GET", "POST"])
def apply():
    if request.method == "POST":
        full_name = request.form["full_name"].strip()
        email = request.form["email"].strip().lower()
        phone = request.form["phone"].strip()
        course = request.form["course"].strip()

        if not is_valid_name(full_name):
            flash("Please enter a valid full name using letters and spaces only.", "danger")
            return redirect(url_for("apply"))

        if not is_valid_email(email):
            flash("Please enter a valid email address before applying.", "danger")
            return redirect(url_for("apply"))

        if course not in COURSE_CATALOG:
            flash("Please select a valid course.", "danger")
            return redirect(url_for("apply"))

        existing_student = Student.query.filter_by(email=email).first()
        if existing_student:
            flash("This email is already registered!", "danger")
            return redirect(url_for("apply"))

        saved_documents = []
        for field_name, label in DOCUMENT_FIELDS.items():
            document = request.files.get(field_name)
            if not document or not document.filename:
                flash(f"Please upload your {label.lower()}.", "danger")
                return redirect(url_for("apply"))
            if not allowed_document(document.filename):
                flash("Documents must be PDF, PNG, JPG, or JPEG files.", "danger")
                return redirect(url_for("apply"))

            filename = secure_filename(document.filename)
            stored_name = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}_{field_name}_{filename}"
            document.save(os.path.join(app.config["UPLOAD_FOLDER"], stored_name))
            saved_documents.append(stored_name)

        new_student = Student(
            full_name=full_name,
            email=email,
            phone=phone,
            course=course,
            document_names="|".join(saved_documents),
        )

        db.session.add(new_student)
        db.session.commit()

        flash("Application submitted successfully!", "success")
        return redirect(url_for("home"))

    return render_template("apply.html", courses=COURSE_CATALOG, document_fields=DOCUMENT_FIELDS)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        if not is_valid_email(email):
            flash("Please enter a valid email address.", "danger")
            return redirect(url_for("login"))

        student = Student.query.filter_by(email=email).first()
        if student:
            session["student_id"] = student.id
            flash("Login successful!", "success")
            return redirect(url_for("status"))

        flash("Email not found. Please apply first.", "danger")
        return redirect(url_for("login"))
    return render_template("login.html")


@app.route("/status", methods=["GET", "POST"])
def status():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        if not is_valid_email(email):
            flash("Please enter a valid email address.", "danger")
            return redirect(url_for("status"))

        student = Student.query.filter_by(email=email).first()
        if student:
            return render_template(
                "status.html",
                student=student,
                course_info=COURSE_CATALOG.get(student.course),
                documents=document_list(student),
                fee_summary=fee_summary(student),
                hostel_options=HOSTEL_OPTIONS,
                hostel_summary=hostel_summary(student),
            )

        flash("No application found for this email.", "danger")
        return redirect(url_for("status"))

    if "student_id" in session:
        student = Student.query.get(session["student_id"])
        return render_template(
            "status.html",
            student=student,
            course_info=COURSE_CATALOG.get(student.course),
            documents=document_list(student),
            fee_summary=fee_summary(student),
            hostel_options=HOSTEL_OPTIONS,
            hostel_summary=hostel_summary(student),
        )

    return render_template("status.html")


@app.route("/pay-fee/<int:student_id>", methods=["POST"])
def pay_fee(student_id):
    student = Student.query.get_or_404(student_id)
    if session.get("student_id") != student.id:
        flash("Please login to pay your course fee.", "danger")
        return redirect(url_for("login"))
    if student.application_status != "Approved":
        flash("Fee payment is enabled after admin approval.", "danger")
        return redirect(url_for("status"))

    summary = fee_summary(student)
    try:
        amount = int(request.form["payment_amount"])
    except (KeyError, TypeError, ValueError):
        flash("Please enter a valid payment amount.", "danger")
        return redirect(url_for("status"))

    if amount < 1000:
        flash("Minimum partial payment is Rs. 1,000.", "danger")
        return redirect(url_for("status"))
    if amount > summary["balance"]:
        flash("Payment amount cannot be greater than the remaining balance.", "danger")
        return redirect(url_for("status"))

    student.fee_amount_paid = (student.fee_amount_paid or 0) + amount
    updated_summary = fee_summary(student)
    student.fee_status = "Paid" if updated_summary["balance"] == 0 else "Partially Paid"
    student.fee_paid_on = datetime.utcnow()
    db.session.commit()
    flash(f"Payment of {format_rupees(amount)} recorded successfully.", "success")
    return redirect(url_for("status"))


@app.route("/apply-hostel/<int:student_id>", methods=["POST"])
def apply_hostel(student_id):
    student = Student.query.get_or_404(student_id)
    if session.get("student_id") != student.id:
        flash("Please login to apply for hostel.", "danger")
        return redirect(url_for("login"))
    if student.application_status != "Approved":
        flash("Hostel application opens after admission approval.", "danger")
        return redirect(url_for("status"))

    hostel_type = request.form.get("hostel_type", "").strip()
    if hostel_type not in HOSTEL_OPTIONS:
        flash("Please select a valid hostel option.", "danger")
        return redirect(url_for("status"))

    student.hostel_status = "Applied"
    student.hostel_type = hostel_type
    student.hostel_applied_on = datetime.utcnow()
    student.hostel_fee_amount_paid = student.hostel_fee_amount_paid or 0
    db.session.commit()
    flash(f"Hostel application submitted for {hostel_type}.", "success")
    return redirect(url_for("status"))


@app.route("/pay-hostel-fee/<int:student_id>", methods=["POST"])
def pay_hostel_fee(student_id):
    student = Student.query.get_or_404(student_id)
    if session.get("student_id") != student.id:
        flash("Please login to pay your hostel fee.", "danger")
        return redirect(url_for("login"))
    if student.application_status != "Approved" or student.hostel_status != "Applied":
        flash("Please apply for hostel before paying hostel fees.", "danger")
        return redirect(url_for("status"))

    summary = hostel_summary(student)
    try:
        amount = int(request.form["hostel_payment_amount"])
    except (KeyError, TypeError, ValueError):
        flash("Please enter a valid hostel payment amount.", "danger")
        return redirect(url_for("status"))

    if amount < 1000:
        flash("Minimum hostel partial payment is Rs. 1,000.", "danger")
        return redirect(url_for("status"))
    if amount > summary["balance"]:
        flash("Hostel payment cannot be greater than the remaining balance.", "danger")
        return redirect(url_for("status"))

    student.hostel_fee_amount_paid = (student.hostel_fee_amount_paid or 0) + amount
    student.hostel_fee_paid_on = datetime.utcnow()
    db.session.commit()
    flash(f"Hostel payment of {format_rupees(amount)} recorded successfully.", "success")
    return redirect(url_for("status"))


@app.route("/admin")
@admin_required
def admin():
    students = Student.query.all()
    return render_template(
        "admin.html",
        students=students,
        document_list=document_list,
        fee_summary=fee_summary,
        hostel_summary=hostel_summary,
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        if (
            username == app.config["ADMIN_USERNAME"]
            and password == app.config["ADMIN_PASSWORD"]
        ):
            session["admin_logged_in"] = True
            flash("Admin login successful!", "success")
            return redirect(url_for("admin"))

        flash("Invalid admin username or password.", "danger")
        return redirect(url_for("admin_login"))

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    flash("Admin logged out successfully.", "success")
    return redirect(url_for("admin_login"))


@app.route("/approve/<int:student_id>", methods=["POST"])
@admin_required
def approve(student_id):
    student = Student.query.get_or_404(student_id)
    student.application_status = "Approved"
    student.rejection_reason = None
    db.session.commit()
    flash(f"Profile for {student.full_name} validated and approved!", "success")
    return redirect(url_for("admin"))


@app.route("/reject/<int:student_id>", methods=["POST"])
@admin_required
def reject(student_id):
    student = Student.query.get_or_404(student_id)
    rejection_reason = request.form["rejection_reason"].strip()

    if not rejection_reason:
        flash("Please provide a reason before rejecting the student.", "danger")
        return redirect(url_for("admin"))

    student.application_status = "Rejected"
    student.rejection_reason = rejection_reason
    db.session.commit()
    flash(f"Profile for {student.full_name} has been rejected.", "danger")
    return redirect(url_for("admin"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
