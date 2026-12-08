# Security Test Plan

Run automated tests from the project root with `.venv` active: `pytest`.

| ID | Test | Procedure | Expected result | Automated |
|---|---|---|---|---|
| T01 | Authentication gate | Request `/dashboard` while signed out | Redirect to login | Yes |
| T02 | Login/logout | Sign in with test account, then sign out | Dashboard then login page | Yes |
| T03 | Password policy | Register with a password shorter than 12 chars | Registration rejected | Yes |
| T04 | Upload/download | Upload a small TXT file and download it | Bytes match | Yes |
| T05 | Ownership/IDOR | Sign in as a second user and request first user's file ID | 404, no file disclosure | Yes |
| T06 | File extension | Upload `.exe` | Rejected | Yes |
| T07 | Admin authorization | Normal user requests `/admin` | 403 | Yes |
| T08 | Admin dashboard | Administrator requests `/admin` | Dashboard visible | Yes |
| T09 | Path-like filename | Upload a filename containing `../` | Server storage name remains UUID-based | Yes |
| T10 | Security logging | Sign in and inspect events | Successful login event recorded | Yes |
| T11 | Request size | Upload a file larger than configured limit | HTTP 413 | Yes |
| T12 | CSRF | Submit a POST without a CSRF token | HTTP 400 | Yes |
| T13 | SQL injection probe | Enter a quote/SQL-like string as email | Login fails; no database error or bypass | Yes |
| T14 | Rate limiting | Repeatedly submit login POST requests | Throttling response after configured threshold | Manual |
| T15 | ZAP scan | Scan `http://127.0.0.1:5000` | Review and document actual alerts | Manual |

## Evidence recording

For each manual test, record date/time, app version, exact steps, observed status/result, screenshot or log filename, and whether the expected behavior occurred. Do not manufacture results. If a test fails, record the failure and remediation rather than hiding it.

## Notes

The automated suite uses a temporary SQLite database and temporary upload directory. Rate limiting is disabled in its isolated test configuration so route tests are deterministic; test throttling manually in the running app. The suite is not a penetration test or a guarantee of security.
