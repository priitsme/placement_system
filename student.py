from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from model import db, Student, Drive, Application, Company
from datetime import datetime
from werkzeug.utils import secure_filename
import os

student = Blueprint('student', __name__)

UPLOAD_FOLDER = 'static/resumes'


# =======================
# DASHBOARD
# =======================
@student.route('/dashboard')
def dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))

    student_id = session['user_id']

    # -----------------------
    # APPROVED DRIVES
    # -----------------------
    drives = db.session.query(Drive, Company)\
        .join(Company, Drive.company_id == Company.id)\
        .filter(Drive.status == 'Approved')\
        .all()

    # -----------------------
    # STUDENT APPLICATIONS
    # -----------------------
    applications = db.session.query(Application, Drive, Company)\
        .join(Drive, Application.drive_id == Drive.id)\
        .join(Company, Drive.company_id == Company.id)\
        .filter(Application.student_id == student_id)\
        .all()

    # -----------------------
    # ACTIVE / PAST SPLIT
    # -----------------------
    active_apps = [
        (app, drive, company)
        for app, drive, company in applications
        if drive.status != 'Closed'
    ]

    past_apps = [
        (app, drive, company)
        for app, drive, company in applications
        if drive.status == 'Closed'
    ]

    # -----------------------
    # APPLIED DRIVE IDS
    # -----------------------
    applied_drive_ids = [app.drive_id for app, _, _ in applications]

    student_data = Student.query.get(student_id)

    return render_template(
        'student/dashboard.html',
        drives=drives,
        active_apps=active_apps,
        past_apps=past_apps,
        applied_drive_ids=applied_drive_ids,
        student=student_data
    )


# =======================
# APPLY
# =======================
@student.route('/apply/<int:drive_id>')
def apply(drive_id):
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))

    student_id = session['user_id']

    # prevent duplicate
    existing = Application.query.filter_by(
        student_id=student_id,
        drive_id=drive_id
    ).first()

    if existing:
        flash('Already applied!', 'warning')
        return redirect(url_for('student.dashboard'))

    drive = Drive.query.get(drive_id)

    if not drive or drive.status != 'Approved':
        flash('Drive not available.', 'danger')
        return redirect(url_for('student.dashboard'))

    new_app = Application(
        student_id=student_id,
        drive_id=drive_id,
        application_date=datetime.now().strftime("%d-%m-%Y"),
        status='Applied'
    )

    db.session.add(new_app)
    db.session.commit()

    flash('Applied successfully!', 'success')
    return redirect(url_for('student.dashboard'))


# =======================
# PROFILE
# =======================
@student.route('/profile', methods=['GET', 'POST'])
def profile():
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))

    student = Student.query.get(session['user_id'])

    if request.method == 'POST':
        student.name = request.form.get('name')
        student.email = request.form.get('email')
        student.status = request.form.get('status')

        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('student.profile'))

    return render_template('student/profile.html', student=student)


# =======================
# UPLOAD RESUME
# =======================
@student.route('/upload_resume', methods=['POST'])
def upload_resume():
    if session.get('role') != 'student':
        return redirect(url_for('auth.login'))

    file = request.files.get('resume')

    if not file or file.filename == '':
        flash('No file selected.', 'danger')
        return redirect(url_for('student.dashboard'))

    if not file.filename.lower().endswith('.pdf'):
        flash('Only PDF allowed.', 'danger')
        return redirect(url_for('student.dashboard'))

    # ensure folder exists
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    filename = secure_filename(f"{session['user_id']}.pdf")
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    file.save(filepath)

    student = Student.query.get(session['user_id'])
    student.resume = filepath

    db.session.commit()

    flash('Resume uploaded!', 'success')
    return redirect(url_for('student.dashboard'))