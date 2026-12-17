#!/usr/bin/env bash
# Delete EVERYTHING the Milestone C scripts created: instance, EBS volumes, snapshots, S3 bucket
# (all versions), network, key pair. Run it ONLY when you are completely finished.
# Reads aws/state.env. Safe to re-run: failed steps print "skipped" and the script continues.
set -uo pipefail
cd "$(dirname "$0")"
[ -e state.env ] || { echo "no state.env - nothing to clean"; exit 0; }
source state.env
export AWS_DEFAULT_REGION="${REGION:-us-east-1}"
run() { "$@" >/dev/null 2>&1 || echo "  (skipped/already gone: $*)"; }

empty_bucket() {   # versioned buckets must have every version and delete marker removed first
  local b=$1 out
  for kind in Versions DeleteMarkers; do
    while :; do
      out=$(aws s3api list-object-versions --bucket "$b" --max-items 500 \
            --query "{Objects: $kind[].{Key:Key,VersionId:VersionId}}" --output json 2>/dev/null) || break
      echo "$out" | grep -q '"Objects": null' && break
      aws s3api delete-objects --bucket "$b" --delete "$out" >/dev/null 2>&1 || break
    done
  done
}

echo "== S3"
[ -n "${BUCKET:-}" ] && { empty_bucket "$BUCKET"; run aws s3api delete-bucket --bucket "$BUCKET"; }

echo "== EC2 instance"
[ -n "${INSTANCE:-}" ] && { run aws ec2 terminate-instances --instance-ids "$INSTANCE"; aws ec2 wait instance-terminated --instance-ids "$INSTANCE" 2>/dev/null; }

echo "== EBS volumes and snapshots (everything tagged Project=inventory-mgr)"
for v in $(aws ec2 describe-volumes --filters Name=tag:Project,Values=inventory-mgr --query 'Volumes[].VolumeId' --output text 2>/dev/null); do
  run aws ec2 delete-volume --volume-id "$v"
done
for s in $(aws ec2 describe-snapshots --owner-ids self --filters Name=tag:Project,Values=inventory-mgr --query 'Snapshots[].SnapshotId' --output text 2>/dev/null); do
  run aws ec2 delete-snapshot --snapshot-id "$s"
done

echo "== network"
[ -n "${KEY_NAME:-}" ] && run aws ec2 delete-key-pair --key-name "$KEY_NAME"
[ -n "${SG:-}" ] && run aws ec2 delete-security-group --group-id "$SG"
for rt in "${RT_PUB:-}" "${RT_PRIV:-}"; do
  [ -z "$rt" ] && continue
  for assoc in $(aws ec2 describe-route-tables --route-table-ids "$rt" --query 'RouteTables[0].Associations[?!Main].RouteTableAssociationId' --output text 2>/dev/null); do
    run aws ec2 disassociate-route-table --association-id "$assoc"
  done
  run aws ec2 delete-route-table --route-table-id "$rt"
done
[ -n "${IGW:-}" ] && { run aws ec2 detach-internet-gateway --internet-gateway-id "$IGW" --vpc-id "$VPC"; run aws ec2 delete-internet-gateway --internet-gateway-id "$IGW"; }
for s in "${PUB_SUBNET:-}" "${PRIV_SUBNET:-}"; do [ -n "$s" ] && run aws ec2 delete-subnet --subnet-id "$s"; done
[ -n "${VPC:-}" ] && run aws ec2 delete-vpc --vpc-id "$VPC"

echo "== verify nothing is left"
aws ec2 describe-instances --filters Name=tag:Project,Values=inventory-mgr Name=instance-state-name,Values=pending,running,stopped,stopping --query 'Reservations[].Instances[].InstanceId' --output text
aws ec2 describe-volumes --filters Name=tag:Project,Values=inventory-mgr --query 'Volumes[].VolumeId' --output text
aws ec2 describe-snapshots --owner-ids self --filters Name=tag:Project,Values=inventory-mgr --query 'Snapshots[].SnapshotId' --output text
[ -n "${BUCKET:-}" ] && aws s3api head-bucket --bucket "$BUCKET" 2>&1 | head -1
rm -f state.env app_logins.txt ./*.pem
echo "cleanup finished. Empty lines above mean nothing is left. Also check the console."
