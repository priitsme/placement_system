from flask import Blueprint, request, render_template, redirect, url_for, session, flash, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from model import db, Student, Company

auth = Blueprint('auth', __name__)


# -----------------------
# LOGIN
# -----------------------
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('auth/login.html')

    # read form data
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    role = request.form.get('role', '').lower()

    if not email or not password or not role:
        flash('All fields are required.', 'danger')
        return render_template('auth/login.html')

    # --- Admin ---
    if role == 'admin':
        if email == current_app.config['ADMIN_EMAIL'] and \
           check_password_hash(current_app.config['ADMIN_PASSWORD'], password):
            session['user_id'] = 0
            session['role'] = 'admin'
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')
            return render_template('auth/login.html')
            
    # --- Student ---
    elif role == 'student':
        user = Student.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password, password) or user.status != "Active":
            flash('Invalid email or password.', 'danger')
            return render_template('auth/login.html')
        session['user_id'] = user.id
        session['role'] = 'student'
        return redirect(url_for('student.dashboard'))

    # --- Company ---
    elif role == 'company':
        user = Company.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password, password):
            flash('Invalid email or password.', 'danger')
            return render_template('auth/login.html')
        
        if user.approval_status != 'Approved':
            flash('Your account is pending admin approval.', 'warning')
            return render_template('auth/login.html')
        
        if user.status != 'Active':
            flash('Your account is deactivated.', 'warning')
            return render_template('auth/login.html')
        
        session['user_id'] = user.id
        session['role'] = 'company'
        return redirect(url_for('company.dashboard'))

    else:
        flash('Please select a valid role.', 'danger')
        return render_template('auth/login.html')


# -----------------------
# REGISTER — Student
# -----------------------
@auth.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if request.method == 'GET':
        return render_template('auth/register_student.html')

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    confirm = request.form.get('confirm_password', '').strip()

    # validation
    if not name or not email or not password or not confirm:
        flash('All fields are required.', 'danger')
        return render_template('auth/register_student.html')

    if password != confirm:
        flash('Passwords do not match.', 'danger')
        return render_template('auth/register_student.html')

    if Student.query.filter_by(email=email).first():
        flash('Email is already registered.', 'danger')
        return render_template('auth/register_student.html')

    new_student = Student(
        name=name,
        email=email,
        password=generate_password_hash(password)
    )

    db.session.add(new_student)
    db.session.commit()
    print("STUDENT ADDED:", new_student.id)  # 👈 ADD THIS

    flash('Registration successful! Please log in.', 'success')
    return redirect(url_for('auth.login'))


# -----------------------
# REGISTER — Company
# -----------------------
@auth.route('/register/company', methods=['GET', 'POST'])
def register_company():
    if request.method == 'GET':
        return render_template('auth/register_company.html')

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    confirm = request.form.get('confirm_password', '').strip()
    hr_contact = request.form.get('hr_contact', '').strip()
    website = request.form.get('website', '').strip()

    if not name or not email or not password or not confirm:
        flash('Name, email and password are required.', 'danger')
        return render_template('auth/register_company.html')

    if password != confirm:
        flash('Passwords do not match.', 'danger')
        return render_template('auth/register_company.html')

    if Company.query.filter_by(email=email).first():
        flash('Email is already registered.', 'danger')
        return render_template('auth/register_company.html')

    new_company = Company(
        name=name,
        email=email,
        password=generate_password_hash(password),
        hr_contact=hr_contact,
        website=website,
        approval_status='Pending'
    )
    db.session.add(new_company)
    db.session.commit()

    flash('Registration submitted! Wait for admin approval before logging in.', 'success')
    return redirect(url_for('auth.login'))


# -----------------------
# LOGOUT
# -----------------------
@auth.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('auth.login'))