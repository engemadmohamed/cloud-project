#!/usr/bin/env bash
# Milestone C - create the separate EBS data volume (same AZ as the instance, attached to it)
# and the S3 bucket (versioning ON, Block Public Access ON).
# Run in CloudShell after 01_network_and_ec2.sh. Inputs: aws/state.env. IDs are appended to it.
set -euo pipefail
cd "$(dirname "$0")"
source state.env
export AWS_DEFAULT_REGION="$REGION"
save() { echo "$1=$2" >> state.env; }
[ -z "${VOLUME:-}" ] || { echo "VOLUME already set in state.env - nothing to do"; exit 0; }

echo "== EBS data volume (8 GB gp3) in $AZ"
VOL=$(aws ec2 create-volume --availability-zone "$AZ" --size 8 --volume-type gp3 \
  --tag-specifications 'ResourceType=volume,Tags=[{Key=Name,Value=inventory-mgr-data},{Key=Project,Value=inventory-mgr}]' \
  --query VolumeId --output text)
save VOLUME "$VOL"
aws ec2 wait volume-available --volume-ids "$VOL"
aws ec2 attach-volume --volume-id "$VOL" --instance-id "$INSTANCE" --device /dev/sdf >/dev/null
aws ec2 wait volume-in-use --volume-ids "$VOL"
echo "attached $VOL to $INSTANCE as /dev/sdf"

echo "== S3 bucket"
ACCT=$(aws sts get-caller-identity --query Account --output text)
BUCKET="inventory-mgr-${ACCT}-$RANDOM"
aws s3api create-bucket --bucket "$BUCKET" >/dev/null          # us-east-1 needs no LocationConstraint
save BUCKET "$BUCKET"
aws s3api put-public-access-block --bucket "$BUCKET" --public-access-block-configuration \
  BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-versioning --bucket "$BUCKET" --versioning-configuration Status=Enabled
echo "bucket $BUCKET created, versioning enabled, public access blocked:"
aws s3api get-bucket-versioning --bucket "$BUCKET"
aws s3api get-public-access-block --bucket "$BUCKET" --query PublicAccessBlockConfiguration
