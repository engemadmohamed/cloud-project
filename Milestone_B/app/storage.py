"""Photo storage. Milestone B: local folder only.

The app only calls save_photo() and photo_url(), so in Milestone C an S3
backend (presigned URLs, instance role) can replace this file without
touching app.py.
"""
import os
import uuid

from flask import url_for

UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "/app/uploads")
ALLOWED = {"png", "jpg", "jpeg", "gif", "webp"}


def save_photo(file):
    """Save an uploaded image and return its key, or None if no file was sent."""
    if file is None or not file.filename:
        return None
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED:
        raise ValueError("Photo must be png, jpg, jpeg, gif or webp.")
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    key = f"{uuid.uuid4().hex}.{ext}"  # random name, user filename is never used
    file.save(os.path.join(UPLOAD_DIR, key))
    return key


def photo_url(key):
    return url_for("photo", key=key) if key else None
