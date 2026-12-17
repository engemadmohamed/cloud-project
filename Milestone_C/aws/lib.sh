#!/usr/bin/env bash
# Shared setup for the test scripts (sourced, not run directly).
# Loads aws/state.env, finds the current public IP of the instance and prepares the SSH command.
cd "$(dirname "${BASH_SOURCE[0]}")"
[ -e state.env ] || { echo "state.env missing - run 01_network_and_ec2.sh first"; exit 1; }
source state.env
export AWS_DEFAULT_REGION="$REGION"
aws sts get-caller-identity >/dev/null 2>&1 || { echo "No valid AWS credentials (is the lab session still running?)"; exit 1; }
IP=$(aws ec2 describe-instances --instance-ids "$INSTANCE" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
[ -n "$IP" ] && [ "$IP" != "None" ] || { echo "instance has no public IP - is it running?"; exit 1; }
KEY="./$KEY_NAME.pem"
SSH=(ssh -i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 "ec2-user@$IP")
EVID="$(pwd)/../evidence"; mkdir -p "$EVID"
MYIP="$(curl -s https://checkip.amazonaws.com | tr -d '\n')/32"
# make sure this CloudShell can SSH (the rule may be missing after a new CloudShell session)
aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP" >/dev/null 2>&1 || true
