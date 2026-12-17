"""File storage for photos and the exported report.

STORAGE_BACKEND=local  -> files are kept in UPLOAD_DIR (used for local development)
STORAGE_BACKEND=s3     -> files go to the S3 bucket S3_BUCKET. On EC2 boto3 gets its
                          credentials from the instance role (LabInstanceProfile), so no
                          access keys exist in the code, the image or the .env file.

Files are never public: the app hands out short-lived presigned URLs instead.
"""
import os
import uuid

from flask import url_for

BACKEND = os.environ.get("STORAGE_BACKEND", "local")
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "/app/uploads")
S3_BUCKET = os.environ.get("S3_BUCKET", "")
REGION = os.environ.get("AWS_REGION", "us-east-1")
URL_EXPIRY = int(os.environ.get("PRESIGNED_EXPIRY", "300"))  # seconds
ALLOWED = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
           "gif": "image/gif", "webp": "image/webp"}
REPORT_KEY = "reports/low-stock.csv"  # same key every time, so S3 versioning keeps the history

_client = None


def s3():
    global _client
    if _client is None:
        import boto3
        from botocore.config import Config
        _client = boto3.client("s3", region_name=REGION, config=Config(signature_version="s3v4"))
    return _client


def save_photo(file):
    """Save an uploaded image and return its key, or None if no file was sent."""
    if file is None or not file.filename:
        return None
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED:
        raise ValueError("Photo must be png, jpg, jpeg, gif or webp.")
    key = f"photos/{uuid.uuid4().hex}.{ext}"  # random name, the user's filename is never used
    if BACKEND == "s3":
        s3().upload_fileobj(file.stream, S3_BUCKET, key, ExtraArgs={"ContentType": ALLOWED[ext]})
    else:
        path = os.path.join(UPLOAD_DIR, key)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        file.save(path)
    return key


def photo_url(key):
    if not key:
        return None
    if BACKEND == "s3":
        return s3().generate_presigned_url(
            "get_object", Params={"Bucket": S3_BUCKET, "Key": key}, ExpiresIn=URL_EXPIRY)
    return url_for("photo", key=key)


def save_report(csv_bytes):
    """Store the low-stock report in S3 (overwrites the same key -> new object version)."""
    s3().put_object(Bucket=S3_BUCKET, Key=REPORT_KEY, Body=csv_bytes, ContentType="text/csv")
    return REPORT_KEY


def report_url(key):
    return s3().generate_presigned_url(
        "get_object",
        Params={"Bucket": S3_BUCKET, "Key": key,
                "ResponseContentDisposition": "attachment; filename=low-stock.csv"},
        ExpiresIn=URL_EXPIRY)
