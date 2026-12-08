# STRIDE-Informed Threat Model

## Assets
- User accounts and password hashes.
- Uploaded document contents and metadata.
- Administrator privileges.
- Security event records.

## Trust boundaries
- Browser to local Flask application.
- Authenticated user to administrator-only functions.
- Application process to SQLite and private upload directory.

| Threat | Example | Control in this prototype | Residual risk |
|---|---|---|---|
| Spoofing | Attacker attempts to use another account | Password hashing, login, rate limit | No MFA or account recovery protections |
| Tampering | User alters file ID or role field | Server-side ownership and role checks | Admin account compromise remains serious |
| Repudiation | User disputes an upload/delete action | Security event records | Local logs can be modified by host administrator |
| Information disclosure | User requests another user's file | Ownership check and 404 response | Local machine/database compromise is out of scope |
| Denial of service | Oversized uploads or repeated login attempts | 5 MB request cap and rate limiting | No distributed rate limiting or resource quotas |
| Elevation of privilege | Normal user opens admin route | Server-side role check | Admin role assignment must be tightly controlled |

## Ethical boundary
All testing is limited to the local application on `127.0.0.1` and dummy data. No college, organizational or third-party systems are in scope.
