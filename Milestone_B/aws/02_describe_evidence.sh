#!/usr/bin/env bash
# Milestone B - collect EC2/VPC evidence (read-only commands, safe to re-run).
# Output goes to evidence/aws_vpc_ec2.txt. Requires aws/state.env from 01_network_and_ec2.sh.
set -euo pipefail
cd "$(dirname "$0")"
source state.env
export AWS_DEFAULT_REGION="${REGION:-us-east-1}"
mkdir -p ../evidence
OUT=../evidence/aws_vpc_ec2.txt
{
  echo "== date: $(date -u +%FT%TZ)"
  echo "== VPC";            aws ec2 describe-vpcs --vpc-ids "$VPC" --query 'Vpcs[].{Id:VpcId,Cidr:CidrBlock}' --output table
  echo "== Subnets";        aws ec2 describe-subnets --filters Name=vpc-id,Values="$VPC" --query 'Subnets[].{Id:SubnetId,Cidr:CidrBlock,AZ:AvailabilityZone,Name:Tags[?Key==`Name`]|[0].Value}' --output table
  echo "== Route tables (private one must have NO 0.0.0.0/0 route)"
  aws ec2 describe-route-tables --filters Name=vpc-id,Values="$VPC" --query 'RouteTables[].{Id:RouteTableId,Name:Tags[?Key==`Name`]|[0].Value,Routes:Routes[].DestinationCidrBlock}' --output json
  echo "== Security group rules (no 5432)"
  aws ec2 describe-security-groups --group-ids "$SG" --query 'SecurityGroups[0].IpPermissions[].{Port:FromPort,Cidr:IpRanges[].CidrIp}' --output json
  echo "== EC2 instance"
  aws ec2 describe-instances --instance-ids "$INSTANCE" --query 'Reservations[0].Instances[0].{Id:InstanceId,Type:InstanceType,State:State.Name,AZ:Placement.AvailabilityZone,PublicIp:PublicIpAddress,Profile:IamInstanceProfile.Arn}' --output table
  aws ec2 describe-instance-status --instance-ids "$INSTANCE" --query 'InstanceStatuses[0].{System:SystemStatus.Status,Instance:InstanceStatus.Status}' --output table
} | tee "$OUT"
