# Evidence Checklist for PBL Report and Slides

Capture your own screenshots after starting the application. Use dummy accounts and dummy files only. Ensure the browser address bar and relevant result are visible where useful.

- [ ] E01 — Login page.
- [ ] E02 — Successful registration and password policy rejection.
- [ ] E03 — User dashboard after login.
- [ ] E04 — Successful permitted file upload and file listing.
- [ ] E05 — Successful download (optionally compare file hash locally).
- [ ] E06 — Rejected unsupported extension.
- [ ] E07 — Ownership test: second user receives 404 for another user's file.
- [ ] E08 — Normal user receives 403 for administrator page.
- [ ] E09 — Administrator dashboard with user/file/event tables.
- [ ] E10 — `pytest` terminal output showing actual test results.
- [ ] E11 — Oversized upload rejection (413).
- [ ] E12 — CSRF missing-token rejection (400), performed only on local app.
- [ ] E13 — OWASP ZAP report and alert review, with date and tool version.
- [ ] E14 — Security event log showing actual actions.

Suggested caption format: `Figure X: [what was tested] — [expected behavior] — [observed result], captured on [date].`

Do not paste placeholders or example output as if it were evidence. Record failed tests too, along with the fix and retest.
