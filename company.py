from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from model import db, Drive, Company, Application, Student

company = Blueprint('company', __name__)


# -----------------------
# DASHBOARD
# -----------------------
@company.route('/dashboard')
def dashboard():
    if session.get('role') != 'company':
        return redirect(url_for('auth.login'))

    company_id = session['user_id']

    company_data = Company.query.get(company_id)

    # Get drives + applicant count
    drives = db.session.query(
        Drive,
        db.func.count(Application.id).label('app_count')
    ).outerjoin(
        Application, Drive.id == Application.drive_id
    ).filter(
        Drive.company_id == company_id
    ).group_by(Drive.id).all()

    return render_template(
        'company/dashboard.html',
        company=company_data,
        drives=drives
    )

# -----------------------
# PROFILE
# -----------------------

from werkzeug.security import check_password_hash, generate_password_hash

@company.route('/profile', methods=['GET', 'POST'])
def profile():
    if session.get('role') != 'company':
        return redirect(url_for('auth.login'))

    company = Company.query.get(session['user_id'])

    if request.method == 'POST':

        action = request.form.get('action')

        # -------------------------
        # UPDATE PROFILE
        # -------------------------
        if action == "update_profile":
            company.name = request.form.get('name')
            company.email = request.form.get('email')
            company.description = request.form.get('description')
            company.website = request.form.get('website')

            db.session.commit()
            flash("Profile updated!", "success")

        # -------------------------
        # CHANGE PASSWORD
        # -------------------------
        elif action == "change_password":

            current = request.form.get('current_password')
            new = request.form.get('new_password')
            confirm = request.form.get('confirm_password')

            # check current password
            if not check_password_hash(company.password, current):
                flash("Current password is wrong", "danger")

            # check match
            elif new != confirm:
                flash("New passwords do not match", "danger")

            # check strength (basic)
            elif len(new) < 6:
                flash("Password must be at least 6 characters", "warning")

            else:
                company.password = generate_password_hash(new)
                db.session.commit()
                flash("Password updated successfully!", "success")

        return redirect(url_for('company.profile'))

    return render_template('company/profile.html', company=company)

# -----------------------
# CREATE DRIVE
# -----------------------
@company.route('/create_drive', methods=['GET', 'POST'])
def create_drive():
    if session.get('role') != 'company':
        return redirect(url_for('auth.login'))

    company = Company.query.get(session['user_id'])

    if company.approval_status != 'Approved':
        flash('You are not approved yet.', 'danger')
        return redirect(url_for('company.dashboard'))

    if request.method == 'POST':
        new_drive = Drive(
            company_id=session['user_id'],
            title=request.form.get('title'),
            description=request.form.get('description'),
            eligibility_criteria=request.form.get('eligibility'),
            deadline=request.form.get('deadline'),
            status='Pending'
        )

        db.session.add(new_drive)
        db.session.commit()

        flash('Drive created. Waiting for admin approval.', 'success')
        return redirect(url_for('company.dashboard'))

    return render_template('company/create_drive.html')


@company.route('/edit_drive/<int:id>', methods=['GET', 'POST'])
def edit_drive(id):
    drive = Drive.query.get(id)

    if not drive:
        flash('Drive not found.', 'danger')
        return redirect(url_for('company.dashboard'))
    
    if drive.status == 'Closed':
        flash('Cannot edit a closed drive.', 'danger')
        return redirect(url_for('company.dashboard'))

    if drive.company_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('company.dashboard'))

    # ✅ THIS MUST BE INSIDE FUNCTION
    if request.method == 'POST':
        drive.title = request.form.get('title')
        drive.description = request.form.get('description')
        drive.eligibility_criteria = request.form.get('eligibility')

        from datetime import datetime
        deadline_str = request.form.get('deadline')
        if deadline_str:
            drive.deadline = datetime.strptime(deadline_str, '%Y-%m-%d')

        db.session.commit()

        flash('Drive updated.', 'success')
        return redirect(url_for('company.dashboard'))

    return render_template('company/edit_drive.html', drive=drive)

# -----------------------
# DELETE DRIVE
# -----------------------
@company.route('/delete_drive/<int:id>')
def delete_drive(id):
    
    drive = Drive.query.get(id)

    if not drive:
        flash('Drive not found.', 'danger')
        return redirect(url_for('company.dashboard'))
    
    if drive.company_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('company.dashboard'))
    
    Application.query.filter_by(drive_id=id).delete()

    db.session.delete(drive)
    db.session.commit()

    flash('Drive deleted.', 'danger')
    return redirect(url_for('company.dashboard'))


# -----------------------
# CLOSE DRIVE
# -----------------------
@company.route('/close_drive/<int:id>')
def close_drive(id):
    drive = Drive.query.get(id)

    if not drive:
        flash('Drive not found.', 'danger')
        return redirect(url_for('company.dashboard'))

    if drive.company_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('company.dashboard'))

    drive.status = 'Closed'
    db.session.commit()

    flash('Drive closed.', 'warning')
    return redirect(url_for('company.dashboard'))


# -----------------------
# VIEW APPLICATIONS
# -----------------------
@company.route('/applications/<int:drive_id>')
def view_applications(drive_id):
    apps = db.session.query(
        Application, Student
    ).join(
        Student, Application.student_id == Student.id
    ).filter(
        Application.drive_id == drive_id
    ).all()

    return render_template(
        'company/applications.html',
        applications=apps,
        drive_id=drive_id
    )


# -----------------------
# UPDATE STATUS
# -----------------------
@company.route('/update_status/<int:app_id>/<status>')
def update_status(app_id, status):
    app = Application.query.get(app_id)

    # normalize input
    status = status.strip()

    app.status = status
    db.session.commit()

    flash('Status updated.', 'success')
    return redirect(request.referrer)