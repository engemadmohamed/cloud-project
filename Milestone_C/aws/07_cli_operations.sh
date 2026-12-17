#!/usr/bin/env bash
# R7 / T7 - reusable AWS CLI script: a read-only status report over EC2, EBS and S3.
#
# Usage:   bash 07_cli_operations.sh            (uses aws/state.env written by the setup scripts)
#          INSTANCE=i-... VOLUME=vol-... BUCKET=name REGION=us-east-1 bash 07_cli_operations.sh
# Inputs:  INSTANCE, VOLUME, BUCKET, REGION (from state.env or the environment). No credentials in
#          the script: it uses whatever the shell already has (CloudShell / lab session).
# Expected: instance state, attached volumes, snapshots, bucket versioning/public-access settings,
#          object versions. Output is also saved to evidence/aws_cli_operations.txt.
# Safe error handling: every command is read-only; a failing command is reported and counted but
#          the script continues, and it exits non-zero if anything failed.
set -uo pipefail
cd "$(dirname "$0")"
[ -e state.env ] && source state.env
: "${REGION:=us-east-1}"; export AWS_DEFAULT_REGION="$REGION"
for v in INSTANCE VOLUME BUCKET; do
  [ -n "${!v:-}" ] || { echo "missing $v (set it in the environment or run the setup scripts)"; exit 2; }
done
aws sts get-caller-identity >/dev/null 2>&1 || { echo "no valid AWS credentials in this shell"; exit 2; }
mkdir -p ../evidence
FAILED=0
step() { echo; echo "== $1"; shift; "$@" || { echo "!! command failed: $*"; FAILED=$((FAILED+1)); }; }

{
echo "date: $(date -u +%FT%TZ)  region: $REGION"
step "EC2: instance state"        aws ec2 describe-instances --instance-ids "$INSTANCE" --query 'Reservations[0].Instances[0].{State:State.Name,Type:InstanceType,AZ:Placement.AvailabilityZone,PublicIp:PublicIpAddress}' --output table
step "EC2: instance status checks" aws ec2 describe-instance-status --instance-ids "$INSTANCE" --query 'InstanceStatuses[0].{System:SystemStatus.Status,Instance:InstanceStatus.Status}' --output table
step "EBS: volumes of the project" aws ec2 describe-volumes --filters Name=tag:Project,Values=inventory-mgr --query 'Volumes[].{Id:VolumeId,Size:Size,State:State,AttachedTo:Attachments[0].InstanceId,Device:Attachments[0].Device}' --output table
step "EBS: snapshots"              aws ec2 describe-snapshots --owner-ids self --filters Name=tag:Project,Values=inventory-mgr --query 'Snapshots[].{Id:SnapshotId,State:State,Size:VolumeSize,Started:StartTime}' --output table
step "S3: versioning"              aws s3api get-bucket-versioning --bucket "$BUCKET"
step "S3: Block Public Access"     aws s3api get-public-access-block --bucket "$BUCKET" --query PublicAccessBlockConfiguration
step "S3: objects (photos)"        aws s3 ls "s3://$BUCKET/photos/"
step "S3: versions of the report"  aws s3api list-object-versions --bucket "$BUCKET" --prefix reports/ --query 'Versions[].{Key:Key,Version:VersionId,Latest:IsLatest,Modified:LastModified}' --output table
echo; echo "failed commands: $FAILED"
} 2>&1 | tee ../evidence/aws_cli_operations.txt
exit "${PIPESTATUS[0]}"
