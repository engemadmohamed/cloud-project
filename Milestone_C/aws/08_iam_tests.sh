#!/usr/bin/env bash
# R3 / T6 - IAM evidence. Runs the checks FROM THE EC2 INSTANCE, so they use the instance role
# (LabInstanceProfile -> LabRole), exactly like the application does.
#  - which identity is used (the role, not an IAM user)
#  - no access keys exist on the server (env vars or ~/.aws)
#  - ALLOWED: list the bucket, write and read an object
#  - DENIED:  aws iam create-user  (expected AccessDenied)
#  - try to read the role's policy for the permission matrix (may be denied by the lab)
# Output: evidence/iam_tests.txt
set -uo pipefail
source "$(dirname "$0")/lib.sh"
"${SSH[@]}" "BUCKET=$BUCKET AWS_DEFAULT_REGION=$REGION bash -s" <<'REMOTE' 2>&1 | tee "$EVID/iam_tests.txt"
echo "== date $(date -u +%FT%TZ)"
echo "== identity used on the server"; aws sts get-caller-identity
echo "== access keys on the server? (expect: none)"
env | grep -c '^AWS_ACCESS_KEY_ID' || true
ls ~/.aws 2>&1 | head -1
echo "== ALLOWED 1: list bucket"; aws s3 ls "s3://$BUCKET/" && echo "RESULT: allowed (as expected)"
echo "== ALLOWED 2: write and read an object"
echo "iam test $(date -u +%FT%TZ)" > /tmp/iam-test.txt
aws s3 cp /tmp/iam-test.txt "s3://$BUCKET/tests/iam-test.txt" && aws s3 cp "s3://$BUCKET/tests/iam-test.txt" - && echo "RESULT: allowed (as expected)"
echo "== DENIED: create an IAM user (expect AccessDenied)"
if aws iam create-user --user-name denied-test-user 2>/tmp/err.txt; then
  echo "RESULT: UNEXPECTED - user was created, deleting it"; aws iam delete-user --user-name denied-test-user
else
  cat /tmp/err.txt; echo "RESULT: denied (as expected)"
fi
echo "== role policy for the permission matrix (may be denied in the lab)"
aws iam get-instance-profile --instance-profile-name LabInstanceProfile --query 'InstanceProfile.Roles[].RoleName' --output text 2>&1 | head -3
aws iam list-attached-role-policies --role-name LabRole 2>&1 | head -15
aws iam list-role-policies --role-name LabRole 2>&1 | head -15
REMOTE
