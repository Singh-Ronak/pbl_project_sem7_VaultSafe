# VaultSafe — Secure File Upload and Document Management System

**Course:** CSSF4017P — OS, Application & Cloud Security (Semester VII)  
**Primary track:** Track D — Application Security (Unit IV, CO4)

VaultSafe is a local demonstration application for secure account access and private document storage. It demonstrates password hashing, authenticated sessions, role-based authorization, CSRF protection, upload allow-listing, randomized storage names, ownership checks, request size limits, rate limiting and security event logging.

> Educational project only. Run locally. Do not upload confidential documents or expose this development server to the public internet. The project is a learning prototype, not a production document-management service.

## 1. Problem statement and objectives

A file portal must prevent unauthenticated access, cross-user document access, unsafe file types and unauthorized administrative actions. VaultSafe implements a small local application so these controls can be configured, tested and demonstrated with repeatable evidence.

Objectives:
- Provide registration, login and logout.
- Store password hashes rather than plaintext passwords.
- Separate normal users from administrators.
- Keep file metadata in SQLite and file bytes in a private server-side directory.
- Restrict uploads to PDF, PNG, JPG/JPEG and TXT, with a 5 MB request limit.
- Generate unpredictable storage names and never use a submitted path as a storage path.
- Enforce ownership checks for downloads and deletion.
- Record security-relevant events for the administrator.
- Supply automated tests for core security behavior.

## 2. Technologies

- Python 3.11 or newer
- Flask 3.1, Flask-Login, Flask-SQLAlchemy
- Flask-WTF CSRF protection
- Flask-Limiter request throttling
- SQLite database
- HTML, CSS and Jinja templates
- pytest
- OWASP ZAP (optional, for local dynamic testing)

All dependencies are free/open-source. No cloud account or payment details are required.

## 3. Architecture

```mermaid
flowchart TD
  B[Browser] -->|HTTP localhost| F[Flask routes]
  F --> A[Flask-Login authentication]
  F --> C[CSRF and rate limiting]
  F --> V[Upload validation and authorization]
  A --> D[(SQLite users and metadata)]
  V --> D
  V --> S[Private uploads directory]
  F --> L[(Security event log)]
```

The browser sends requests to Flask. Authentication and role checks protect routes. Metadata and accounts are stored in SQLite. File content is saved under a random server-generated name in `instance/uploads`; downloads are served only after an ownership or administrator check.

## 4. Folder structure

```text
Secure_File_Upload_PBL_Project/
├── app/
│   ├── __init__.py          # App factory, extensions and CLI commands
│   ├── models.py            # User, StoredFile and SecurityEvent models
│   ├── routes.py            # Authentication, upload, download and admin routes
│   ├── security.py          # Allow-list validation and event logging
│   ├── templates/           # Jinja HTML pages
│   └── static/style.css
├── docs/
│   ├── TEST_PLAN.md
│   ├── EVIDENCE_CHECKLIST.md
│   └── THREAT_MODEL.md
├── tests/
│   ├── conftest.py
│   └── test_security.py
├── instance/uploads/        # Created automatically; do not commit user files
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── run.py
```

## 5. Windows setup (PowerShell)

Install Python 3.11+ and VS Code. During Python installation, enable **Add Python to PATH**. Extract the ZIP, open the extracted project folder in VS Code, then choose **Terminal → New Terminal**.

Check Python:

```powershell
py --version
```

Create and activate a virtual environment:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this for the current terminal only, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install packages:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create a local `.env` file by copying the example:

```powershell
Copy-Item .env.example .env
```

For a local class demonstration, replace `SECRET_KEY` in `.env` with a long random value. Example generation command:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Paste the generated value into `.env`. Keep `.env` private and never submit it. The app defaults to SQLite and creates its database tables when started.

## 6. Initialize the database and create an administrator

With the virtual environment active:

```powershell
flask --app run.py init-db
flask --app run.py create-admin
```

Enter an email and a password of at least 12 characters when prompted. The administrator is created interactively; no default administrator password is shipped in the project.

## 7. Start the application

```powershell
python run.py
```

Open **http://127.0.0.1:5000** in your browser. The server binds to loopback only. Press `Ctrl+C` in the terminal to stop it.

Register a normal user through the Register page. Sign in with the administrator account created in the terminal to view the Admin page. Use dummy documents only.

## 8. How to demonstrate features

1. Register a normal user with a test email and a unique 12+ character password.
2. Sign in and capture the dashboard.
3. Upload a small `.txt`, `.pdf`, `.png` or `.jpg` test file.
4. Download the file and confirm it matches the uploaded test file.
5. Try an unsupported extension such as `.exe`; the application should reject it.
6. Sign in as a second user and attempt to access the first user's file URL; the application should return 404.
7. Sign in as the administrator and open `/admin` to view accounts, file metadata and recent security events.
8. Do not use real passwords, personal data or confidential documents.

## 9. Automated security tests

From the project root, with the virtual environment active:

```powershell
pytest
```

The tests use a temporary SQLite database and temporary upload directory. They do not modify the demonstration database. Tests cover login protection, logout, password length validation, file upload/download, ownership isolation, invalid extension rejection, admin-only access, path-like filenames and event logging.

Test coverage is not a complete security certification. See `docs/TEST_PLAN.md` for manual cases and known gaps.

## 10. OWASP ZAP local scan

1. Start VaultSafe using `python run.py`.
2. Open OWASP ZAP and choose the standard automated scan or manual explore workflow.
3. Set the target to `http://127.0.0.1:5000`.
4. Scan only this local application that you own. Do not add external targets.
5. Review alerts, distinguish false positives from confirmed issues, and save the report with the date and ZAP version.
6. Do not claim a clean scan unless you actually ran it and reviewed the results.

ZAP may report missing HTTPS-related headers because this is a loopback HTTP development server. A production deployment would require HTTPS, a hardened reverse proxy and secure cookie settings. Do not expose the Flask development server publicly.

## 11. Security controls and limitations

Implemented controls:
- Werkzeug password hashing.
- Flask-Login session handling and HttpOnly/SameSite cookie settings.
- Flask-WTF CSRF protection on forms.
- Flask-Limiter throttles registration and login POST requests.
- SQLAlchemy ORM parameterizes database operations.
- Server-side role and file ownership checks.
- Upload extension/content-type allow-list and global 5 MB request limit.
- UUID-based storage names and `send_from_directory` for downloads.
- Security events for selected account and file operations.

Limitations to discuss honestly in the report:
- MIME type is based on the request's content type, which can be spoofed. Production systems should inspect file signatures, scan files with a maintained malware scanner and consider content disarm/reconstruction for supported formats.
- The allowed type list is intentionally small; no archive or executable formats are accepted.
- SQLite and local disk storage are intended for a single-machine demonstration, not horizontal scaling or high availability.
- There is no email verification, password reset workflow, multi-factor authentication or account lockout workflow.
- The development server uses HTTP on localhost. Production requires HTTPS and hardened deployment configuration.
- Admin role assignment is demonstrated in the admin panel; restrict administrator creation and role changes carefully in a real system.
- Logs contain source IP addresses for demonstration; define retention and privacy rules before production use.

## 12. Troubleshooting

- **`py` not recognized:** reinstall Python and enable PATH, or use `python` if available.
- **Activation is blocked:** use the current-process execution policy command shown above.
- **`pip` not recognized:** run `python -m pip install -r requirements.txt`.
- **Port 5000 is busy:** close the other local service using the port before starting VaultSafe.
- **CSRF token missing:** use the forms in the application rather than manually submitting POST requests without a CSRF token.
- **Upload rejected:** use only PDF, PNG, JPG/JPEG or TXT and keep the request under 5 MB.
- **Admin page forbidden:** sign in with the administrator account created by `flask --app run.py create-admin`.

## 13. Assignment alignment

This project aligns with the assignment's Track D example of a secure file-upload service and a web application with secure login, session handling and role-based access. The assignment requires a hands-on implementation, testing evidence, a 3,000–4,500-word report and 10–12 presentation slides. The project ZIP is the implementation starting point; students must run it, collect genuine screenshots/logs/test results, explain the technical work in their own words and prepare the report/slides using their own evidence.

The assignment states that AI-generated content is limited to 20% unless the LMS says otherwise. Disclose any AI assistance in the report's AI-Tool Disclosure section and acknowledge reused open-source material. Do not submit work you cannot explain.
