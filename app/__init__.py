import os
from pathlib import Path
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

load_dotenv()
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
limiter = Limiter(key_func=get_remote_address, default_limits=[])


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config.from_mapping(
        SECRET_KEY=os.getenv('SECRET_KEY', 'dev-only-change-this-secret-key-please'),
        SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL', 'sqlite:///secure_uploads.db'),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=os.path.abspath(os.getenv('UPLOAD_FOLDER', os.path.join(app.instance_path, 'uploads'))),
        MAX_CONTENT_LENGTH=int(os.getenv('MAX_CONTENT_LENGTH', 5 * 1024 * 1024)),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=os.getenv('SESSION_COOKIE_SECURE', 'false').lower() == 'true',
        WTF_CSRF_TIME_LIMIT=3600,
    )
    if test_config:
        app.config.update(test_config)
    Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'main.login'
    login_manager.login_message_category = 'warning'
    csrf.init_app(app)
    limiter.init_app(app)

    from .models import User
    from .routes import main
    app.register_blueprint(main)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.errorhandler(413)
    def too_large(_error):
        return render_template('error.html', message='File is larger than the 5 MB upload limit.'), 413

    @app.cli.command('init-db')
    def init_db():
        db.create_all()
        print('Database tables created.')

    @app.cli.command('create-admin')
    def create_admin():
        import getpass
        from .models import User
        from werkzeug.security import generate_password_hash
        email = input('Admin email: ').strip().lower()
        password = getpass.getpass('Admin password (minimum 12 characters): ')
        if len(password) < 12:
            print('Password must contain at least 12 characters.')
            return
        if User.query.filter_by(email=email).first():
            print('A user with that email already exists.')
            return
        db.session.add(User(email=email, password_hash=generate_password_hash(password), role='admin'))
        db.session.commit()
        print('Administrator account created.')

    return app
