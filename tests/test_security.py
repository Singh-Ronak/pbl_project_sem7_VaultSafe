import io
from conftest import login
from app.models import StoredFile, SecurityEvent
from app import db


def test_dashboard_requires_login(client):
    response = client.get('/dashboard')
    assert response.status_code == 302


def test_login_and_logout(client):
    response = login(client)
    assert response.status_code == 200
    assert b'Your documents' in response.data
    response = client.post('/logout', follow_redirects=True)
    assert b'Welcome back' in response.data


def test_registration_requires_long_password(client):
    response = client.post('/register', data={'email': 'new@example.test', 'password': 'short'}, follow_redirects=True)
    assert b'at least 12 characters' in response.data


def test_upload_download_and_owner_isolation(app, client):
    login(client)
    response = client.post('/upload', data={'file': (io.BytesIO(b'hello file'), 'notes.txt', 'text/plain')}, content_type='multipart/form-data', follow_redirects=True)
    assert b'File uploaded successfully' in response.data
    with app.app_context():
        record = StoredFile.query.one()
        file_id = record.id
    downloaded = client.get(f'/download/{file_id}')
    assert downloaded.status_code == 200
    assert downloaded.data == b'hello file'
    client.post('/logout')
    login(client, 'bob@example.test', 'another-secure-pass')
    denied = client.get(f'/download/{file_id}')
    assert denied.status_code == 404


def test_reject_disallowed_extension(client):
    login(client)
    response = client.post('/upload', data={'file': (io.BytesIO(b'nope'), 'payload.exe', 'application/octet-stream')}, content_type='multipart/form-data', follow_redirects=True)
    assert b'File type not allowed' in response.data


def test_user_cannot_open_admin(client):
    login(client)
    assert client.get('/admin').status_code == 403


def test_admin_can_open_admin_dashboard(client):
    login(client, 'admin@example.test', 'admin-secure-password')
    response = client.get('/admin')
    assert response.status_code == 200
    assert b'Security overview' in response.data


def test_path_like_filename_is_stored_as_safe_random_name(app, client):
    login(client)
    client.post('/upload', data={'file': (io.BytesIO(b'data'), '../../private.txt', 'text/plain')}, content_type='multipart/form-data')
    with app.app_context():
        record = StoredFile.query.one()
        assert '/' not in record.storage_name and '\\' not in record.storage_name
        assert record.storage_name != record.original_name


def test_security_event_is_recorded(app, client):
    login(client)
    with app.app_context():
        assert SecurityEvent.query.filter_by(event='login_success').count() == 1


def test_sql_injection_style_login_input_does_not_authenticate(client):
    response = client.post('/login', data={'email': "' OR '1'='1", 'password': 'anything'}, follow_redirects=True)
    assert b'Invalid email or password' in response.data
    assert b'Your documents' not in response.data


def test_csrf_rejects_post_without_token(app, client):
    app.config['WTF_CSRF_ENABLED'] = True
    response = client.post('/login', data={'email': 'alice@example.test', 'password': 'correct-horse-battery'})
    assert response.status_code == 400


def test_oversized_request_is_rejected(app, client):
    app.config['MAX_CONTENT_LENGTH'] = 1024
    login(client)
    response = client.post('/upload', data={'file': (io.BytesIO(b'x' * 4096), 'large.txt', 'text/plain')}, content_type='multipart/form-data')
    assert response.status_code == 413
