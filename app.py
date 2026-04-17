from flask import Flask
from werkzeug.security import generate_password_hash
from model import db
from auth import auth
from admin import admin
from student import student
from company import company
import os
from flask_migrate import Migrate
app = Flask(__name__)
migrate = Migrate(app, db)

# -----------------------
# CONFIG
# -----------------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = '9f8d3c7a1b6e4f2d9c0a7e5b3d8f1a6c4e9b2d7f0a3c6e8b1d4f7a9c2e5b8d0f'
UPLOAD_FOLDER = 'static/resumes'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Admin credentials — stored in config, no DB table needed
app.config['ADMIN_EMAIL'] = 'admin@placement.com'
app.config['ADMIN_PASSWORD'] = generate_password_hash('admin123', method='pbkdf2:sha256', salt_length=8)

# connect db and register blueprints
db.init_app(app)
app.register_blueprint(auth, url_prefix='/auth')
app.register_blueprint(admin, url_prefix='/admin')
app.register_blueprint(student, url_prefix='/student')
app.register_blueprint(company, url_prefix='/company')


# -----------------------
# HOME — redirect to login
# -----------------------
from flask import redirect, url_for
@app.route('/')
def home():
    return redirect(url_for('auth.login'))


# -----------------------
# CREATE DATABASE
# -----------------------



@app.route('/api/stats')
def stats():
    from model import Application

    total = Application.query.count()
    selected = Application.query.filter_by(status='Selected').count()
    rejected = Application.query.filter_by(status='Rejected').count()
    shortlisted = Application.query.filter_by(status='Shortlisted').count()

    return {
        "total": total,
        "selected": selected,
        "rejected": rejected,
        "shortlisted": shortlisted
    }

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

