#!/usr/bin/env bash
# Delete everything 01_network_and_ec2.sh created (reads IDs from aws/state.env).
# Safe to re-run: each step ignores "already deleted" errors.
set -uo pipefail
cd "$(dirname "$0")"
[ -e state.env ] || { echo "no state.env - nothing to clean"; exit 0; }
source state.env
export AWS_DEFAULT_REGION="${REGION:-us-east-1}"
run() { "$@" >/dev/null 2>&1 || echo "  (skipped/already gone: $*)"; }

[ -n "${INSTANCE:-}" ] && { run aws ec2 terminate-instances --instance-ids "$INSTANCE"; aws ec2 wait instance-terminated --instance-ids "$INSTANCE" 2>/dev/null; }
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
rm -f state.env ./*.pem
echo "cleanup finished - verify in the console that nothing is left (instances, volumes, IPs)."
