import pytest
from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

@pytest.fixture()
def app(tmp_path):
    app = create_app({
        'TESTING': True,
        'WTF_CSRF_ENABLED': False,
        'SECRET_KEY': 'test-secret-key-not-for-production',
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + str(tmp_path / 'test.db'),
        'UPLOAD_FOLDER': str(tmp_path / 'uploads'),
        'RATELIMIT_ENABLED': False,
    })
    with app.app_context():
        db.create_all()
        db.session.add(User(email='alice@example.test', password_hash=generate_password_hash('correct-horse-battery'), role='user'))
        db.session.add(User(email='bob@example.test', password_hash=generate_password_hash('another-secure-pass'), role='user'))
        db.session.add(User(email='admin@example.test', password_hash=generate_password_hash('admin-secure-password'), role='admin'))
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()

def login(client, email='alice@example.test', password='correct-horse-battery'):
    return client.post('/login', data={'email': email, 'password': password}, follow_redirects=True)
