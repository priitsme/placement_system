from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from model import Company, Student, Application, Drive, db

admin = Blueprint('admin', __name__)

# -----------------------
# DASHBOARD (ONLY OVERVIEW)
# -----------------------
@admin.route('/dashboard')
def dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_applications = Application.query.count()

    return render_template(
        'admin/dashboard.html',
        total_students=total_students,
        total_companies=total_companies,
        total_applications=total_applications
    )


# -----------------------
# COMPANIES PAGE 
# -----------------------
@admin.route('/companies')
def companies_page():
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    company_view = request.args.get('company_view', 'pending')
    search = request.args.get('search_company', '')

    query = Company.query

    # FILTER
    if company_view == 'approved':
        query = query.filter_by(approval_status='Approved')
    elif company_view == 'rejected':
        query = query.filter_by(approval_status='Rejected')
    elif company_view == 'all':
        query = query
    else:
        query = query.filter_by(approval_status='Pending')

    # SEARCH
    if search:
        query = query.filter(Company.name.ilike(f"{search}%"))

    companies = query.all()

    return render_template(
        'admin/companies.html',
        companies=companies,
        company_view=company_view
    )

# -----------------------
# DRIVES PAGE 
# -----------------------
@admin.route('/drives')
def drives_page():
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    drives = Drive.query.order_by(Drive.id.desc()).all()

    return render_template(
        'admin/drives.html',
        drives=drives
    )


# -----------------------
# APPROVE / REJECT COMPANY
# -----------------------
@admin.route('/approve_company/<int:id>')
def approve_company(id):
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    company = Company.query.get(id)

    if not company:
        flash('Company not found.', 'danger')
        return redirect(url_for('admin.companies_page'))

    if company:
        company.approval_status = 'Approved'
        db.session.commit()
        flash('Company approved successfully!', 'success')

    return redirect(url_for('admin.companies_page'))


@admin.route('/reject_company/<int:id>')
def reject_company(id):
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    company = Company.query.get(id)

    if not company:
        flash('Company not found.', 'danger')
        return redirect(url_for('admin.companies_page'))

    if company:
        company.approval_status = 'Rejected'
        db.session.commit()
        flash('Company rejected.', 'danger')

    return redirect(url_for('admin.companies_page'))
@admin.route('/students')

def students_page():
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    student_view = request.args.get('student_view', 'all')
    search = request.args.get('search_student', '')

    query = Student.query

    # FILTER
    if student_view == 'active':
        query = query.filter_by(status='Active')
    elif student_view == 'inactive':
        query = query.filter_by(status='Inactive')

    # SEARCH
    if search:
        query = query.filter(Student.name.ilike(f"{search}%"))

    students = query.all()

    return render_template(
        'admin/students.html',
        students=students,
        student_view=student_view
    )
# -----------------------
# DEACTIVATE STUDENT
# -----------------------
@admin.route('/deactivate_student/<int:id>')
def deactivate_student(id):
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    student = Student.query.get(id)

    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('admin.dashboard'))

    if student:
        student.status = 'Inactive'
        db.session.commit()
        flash('Student deactivated.', 'warning')

    return redirect(url_for('admin.students_page'))

@admin.route('/activate_student/<int:id>')
def activate_student(id):
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    student = Student.query.get(id)

    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('admin.dashboard'))

    if student:
        student.status = 'Active'
        db.session.commit()
        flash('Student activated.', 'success')

    return redirect(url_for('admin.students_page'))


# -----------------------
# DEACTIVATE COMPANY
# -----------------------
@admin.route('/deactivate_company/<int:id>')
def deactivate_company(id):
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    company = Company.query.get(id)

    if not company:
        flash('Company not found.', 'danger')
        return redirect(url_for('admin.companies_page'))

    if company:
        company.status = 'Inactive'
        db.session.commit()
        flash('Company deactivated.', 'warning')

    return redirect(url_for('admin.companies_page'))


# -----------------------
# APPROVE / REJECT DRIVE
# -----------------------
@admin.route('/approve_drive/<int:id>')
def approve_drive(id):
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    drive = Drive.query.get(id)

    if not drive:
        flash('Drive not found.', 'danger')
        return redirect(url_for('admin.drives_page'))

    if drive:
        drive.status = 'Approved'
        db.session.commit()
        flash('Drive approved!', 'success')

    return redirect(url_for('admin.drives_page'))


@admin.route('/reject_drive/<int:id>')
def reject_drive(id):
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    drive = Drive.query.get(id)

    if not drive:
        flash('Drive not found.', 'danger')
        return redirect(url_for('admin.drives_page'))

    if drive:
        drive.status = 'Rejected'
        db.session.commit()
        flash('Drive rejected.', 'danger')

    return redirect(url_for('admin.drives_page'))


# -----------------------
# COMPLETE DRIVE
# -----------------------
@admin.route('/complete_drive/<int:id>')
def complete_drive(id):
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    drive = Drive.query.get(id)
    
    if not drive:
        flash('Drive not found.', 'danger')
        return redirect(url_for('admin.drives_page'))

    if drive:
        drive.status = 'Closed'
        db.session.commit()
        flash('Drive marked as complete.', 'success')

    return redirect(url_for('admin.drives_page'))

@admin.route('/debug/applications')
def debug_applications():
    apps = Application.query.all()

    result = []
    for app in apps:
        result.append({
            "id": app.id,
            "status": app.status
        })

    return {"applications": result}

from sqlalchemy import func

@admin.route('/api/stats')
def stats():
    if session.get('role') != 'admin':
        return {"error": "Unauthorized"}, 403

    stats = db.session.query(
        Application.status,
        func.count(Application.id)
    ).group_by(Application.status).all()

    return {status: count for status, count in stats}