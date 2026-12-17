"""Offline check of the S3 storage code using moto (a fake S3, no AWS account needed).

Usage (from Milestone_C):  python -I tests/test_s3_storage.py
Needs:  pip install boto3 "moto[s3]" flask
This is NOT the real-AWS test (T4). It only proves the code logic before we try it on AWS:
upload, presigned URL with expiry, report overwritten -> two object versions.
"""
import io
import os
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

os.environ.update(STORAGE_BACKEND="s3", S3_BUCKET="test-bucket", AWS_REGION="us-east-1", PRESIGNED_EXPIRY="120",
                  AWS_ACCESS_KEY_ID="testing", AWS_SECRET_ACCESS_KEY="testing", AWS_SESSION_TOKEN="testing")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

import boto3
from moto import mock_aws
from werkzeug.datastructures import FileStorage

import storage

ok = []


def check(name, cond):
    ok.append(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}")


with mock_aws():
    c = boto3.client("s3", region_name="us-east-1")
    c.create_bucket(Bucket="test-bucket")
    c.put_bucket_versioning(Bucket="test-bucket", VersioningConfiguration={"Status": "Enabled"})

    png = b"\x89PNG\r\n\x1a\n" + b"0" * 20
    key = storage.save_photo(FileStorage(stream=io.BytesIO(png), filename="my photo.PNG"))
    check("photo key is random and under photos/", key.startswith("photos/") and key.endswith(".png") and "my" not in key)
    obj = c.get_object(Bucket="test-bucket", Key=key)
    check("photo stored with image content type", obj["ContentType"] == "image/png")

    url = storage.photo_url(key)
    q = parse_qs(urlparse(url).query)
    check("presigned URL has the short expiry", q.get("X-Amz-Expires") == ["120"])

    try:
        storage.save_photo(FileStorage(stream=io.BytesIO(b"x"), filename="evil.exe"))
        check("non-image upload rejected", False)
    except ValueError:
        check("non-image upload rejected", True)

    storage.save_report(b"id,name\n1,first version\n")
    storage.save_report(b"id,name\n1,second version\n")
    versions = c.list_object_versions(Bucket="test-bucket", Prefix=storage.REPORT_KEY)["Versions"]
    check("overwriting the report keeps 2 versions", len(versions) == 2)
    check("report URL forces download", "attachment" in storage.report_url(storage.REPORT_KEY).replace("%3B", ";").replace("+", " "))

print(f"\n{sum(ok)}/{len(ok)} checks passed")
sys.exit(0 if all(ok) else 1)
