import os
import uuid
from pathlib import Path
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_from_directory, abort
from flask_login import login_user, logout_user, login_required, current_user
from flask_limiter.util import get_remote_address
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from . import db, limiter
from .models import User, StoredFile, SecurityEvent
from .security import validate_upload, log_event

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return redirect(url_for('main.dashboard')) if current_user.is_authenticated else redirect(url_for('main.login'))

@main.route('/register', methods=['GET', 'POST'])
@limiter.limit('5 per hour', methods=['POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        if not email or len(email) > 254 or '@' not in email:
            flash('Enter a valid email address.', 'danger')
        elif len(password) < 12:
            flash('Password must be at least 12 characters.', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('An account with that email already exists.', 'danger')
        else:
            user = User(email=email, password_hash=generate_password_hash(password), role='user')
            db.session.add(user)
            db.session.commit()
            log_event('registration', 'New user registered', user.id)
            flash('Account created. You can now sign in.', 'success')
            return redirect(url_for('main.login'))
    return render_template('register.html')

@main.route('/login', methods=['GET', 'POST'])
@limiter.limit('10 per minute', methods=['POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(request.form.get('password', '')):
            login_user(user)
            log_event('login_success', 'User signed in', user.id)
            return redirect(url_for('main.dashboard'))
        log_event('login_failure', 'Invalid login attempt')
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')

@main.post('/logout')
@login_required
def logout():
    log_event('logout', 'User signed out', current_user.id)
    logout_user()
    return redirect(url_for('main.login'))

@main.route('/dashboard')
@login_required
def dashboard():
    files = StoredFile.query.filter_by(user_id=current_user.id).order_by(StoredFile.created_at.desc()).all()
    return render_template('dashboard.html', files=files)

@main.post('/upload')
@login_required
def upload():
    upload_file = request.files.get('file')
    valid, result = validate_upload(upload_file)
    if not valid:
        log_event('upload_rejected', result, current_user.id)
        flash(result, 'danger')
        return redirect(url_for('main.dashboard'))
    original = result
    safe_original = secure_filename(original)
    if not safe_original:
        flash('Invalid filename.', 'danger')
        return redirect(url_for('main.dashboard'))
    storage_name = f'{uuid.uuid4().hex}{Path(safe_original).suffix.lower()}'
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], storage_name)
    upload_file.save(path)
    size = os.path.getsize(path)
    record = StoredFile(original_name=safe_original[:255], storage_name=storage_name,
                        content_type=upload_file.mimetype, size=size, user_id=current_user.id)
    db.session.add(record)
    db.session.commit()
    log_event('upload_success', f'Uploaded {safe_original}', current_user.id)
    flash('File uploaded successfully.', 'success')
    return redirect(url_for('main.dashboard'))

@main.get('/download/<int:file_id>')
@login_required
def download(file_id):
    record = db.session.get(StoredFile, file_id)
    if not record or (record.user_id != current_user.id and current_user.role != 'admin'):
        log_event('download_denied', f'File record {file_id} unavailable to user', current_user.id)
        abort(404)
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], record.storage_name,
                               as_attachment=True, download_name=record.original_name)

@main.post('/delete/<int:file_id>')
@login_required
def delete_file(file_id):
    record = db.session.get(StoredFile, file_id)
    if not record or (record.user_id != current_user.id and current_user.role != 'admin'):
        abort(404)
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], record.storage_name)
    if os.path.isfile(path):
        os.remove(path)
    db.session.delete(record)
    db.session.commit()
    log_event('file_deleted', f'Deleted file record {file_id}', current_user.id)
    flash('File deleted.', 'success')
    return redirect(url_for('main.admin' if current_user.role == 'admin' else 'main.dashboard'))

@main.get('/admin')
@login_required
def admin():
    if current_user.role != 'admin':
        abort(403)
    users = User.query.order_by(User.created_at.desc()).all()
    events = SecurityEvent.query.order_by(SecurityEvent.created_at.desc()).limit(100).all()
    files = StoredFile.query.order_by(StoredFile.created_at.desc()).all()
    return render_template('admin.html', users=users, events=events, files=files)

@main.post('/admin/user/<int:user_id>/role')
@login_required
def change_role(user_id):
    if current_user.role != 'admin':
        abort(403)
    user = db.session.get(User, user_id)
    if not user or user.id == current_user.id:
        abort(404)
    role = request.form.get('role')
    if role not in {'user', 'admin'}:
        abort(400)
    user.role = role
    db.session.commit()
    log_event('role_changed', f'Changed role for user {user.id} to {role}', current_user.id)
    flash('User role updated.', 'success')
    return redirect(url_for('main.admin'))

@main.errorhandler(403)
def forbidden(_error):
    return render_template('error.html', message='You do not have permission to access this page.'), 403

@main.errorhandler(404)
def not_found(_error):
    return render_template('error.html', message='The requested resource was not found.'), 404
