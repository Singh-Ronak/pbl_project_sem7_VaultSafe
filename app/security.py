import mimetypes
from pathlib import Path
from flask import current_app, request
from . import db
from .models import SecurityEvent

ALLOWED_TYPES = {
    '.pdf': {'application/pdf'},
    '.png': {'image/png'},
    '.jpg': {'image/jpeg'},
    '.jpeg': {'image/jpeg'},
    '.txt': {'text/plain'},
}


def log_event(event, detail='', user_id=None):
    try:
        db.session.add(SecurityEvent(
            user_id=user_id,
            event=event[:100],
            detail=detail[:255],
            ip_address=(request.remote_addr or 'unknown')[:45],
        ))
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception('Could not persist security event')


def validate_upload(upload):
    if not upload or not upload.filename:
        return False, 'Choose a file first.'
    original = Path(upload.filename).name
    suffix = Path(original).suffix.lower()
    if suffix not in ALLOWED_TYPES:
        return False, 'File type not allowed. Allowed: PDF, PNG, JPG and TXT.'
    guessed = (upload.mimetype or mimetypes.guess_type(original)[0] or '').lower()
    if guessed not in ALLOWED_TYPES[suffix]:
        return False, 'The supplied content type does not match the allowed file type.'
    return True, original
