from flask_sqlalchemy import SQLAlchemy

# initialize db (will connect in app.py)
db = SQLAlchemy()

# -----------------------
# STUDENT TABLE
# -----------------------
class Student(db.Model):
    __tablename__ = 'student'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(50), default="Active")
    resume = db.Column(db.String(200))


# -----------------------
# COMPANY TABLE
# -----------------------
class Company(db.Model):
    __tablename__ = 'company'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    hr_contact = db.Column(db.String(100))
    website = db.Column(db.String(200))
    approval_status = db.Column(db.String(50), default="Pending")
    password = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(50), default="Active")
    email = db.Column(db.String(100), unique=True, nullable=False)


# -----------------------
# PLACEMENT DRIVE TABLE
# -----------------------
class Drive(db.Model):
    __tablename__ = 'drive'

    id = db.Column(db.Integer, primary_key=True)

    company_id = db.Column(
        db.Integer,
        db.ForeignKey('company.id'),
        nullable=False
    )

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    eligibility_criteria = db.Column(db.Text)
    deadline = db.Column(db.String(50))

    status = db.Column(db.String(50), default="Pending")


# -----------------------
# APPLICATION TABLE
# -----------------------
class Application(db.Model):
    __tablename__ = 'application'

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey('student.id'),
        nullable=False
    )

    drive_id = db.Column(
        db.Integer,
        db.ForeignKey('drive.id'),
        nullable=False
    )

    application_date = db.Column(db.String(50))
    status = db.Column(db.String(50), default="Applied")

    # 🔥 prevent duplicate applications
    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),
    )