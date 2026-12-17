#!/usr/bin/env bash
# Milestone B - create the custom VPC, two subnets, route tables, internet gateway,
# security group, key pair and ONE EC2 instance (t3.micro) in the Learner Lab.
#
# Run in AWS CloudShell or any shell with the lab's temporary credentials in the
# environment (AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY / AWS_SESSION_TOKEN).
# No credentials are stored in this script. Resource IDs are saved to aws/state.env
# so 99_cleanup.sh can delete exactly what this script created.
#
# Inputs (optional env vars): REGION (default us-east-1), ADMIN_CIDR (default: your
# current public IP /32, looked up automatically).
# Expected result: prints the instance id and public IP at the end.
set -euo pipefail

REGION="${REGION:-us-east-1}"
export AWS_DEFAULT_REGION="$REGION"
STATE="$(dirname "$0")/state.env"
TAG="inventory-mgr"

[ -e "$STATE" ] && { echo "state.env already exists - run 99_cleanup.sh first (or delete it)."; exit 1; }
aws sts get-caller-identity >/dev/null || { echo "No valid AWS credentials in this shell."; exit 1; }

ADMIN_CIDR="${ADMIN_CIDR:-$(curl -s https://checkip.amazonaws.com | tr -d '\n')/32}"
echo "SSH will be allowed only from $ADMIN_CIDR"

save() { echo "$1=$2" >> "$STATE"; }
tag() { aws ec2 create-tags --resources "$1" --tags "Key=Name,Value=$TAG-$2" "Key=Project,Value=$TAG"; }

VPC=$(aws ec2 create-vpc --cidr-block 10.0.0.0/16 --query Vpc.VpcId --output text); save VPC "$VPC"; tag "$VPC" vpc
aws ec2 modify-vpc-attribute --vpc-id "$VPC" --enable-dns-hostnames

AZ=$(aws ec2 describe-availability-zones --query 'AvailabilityZones[0].ZoneName' --output text)
save REGION "$REGION"; save AZ "$AZ"
PUB=$(aws ec2 create-subnet --vpc-id "$VPC" --cidr-block 10.0.1.0/24 --availability-zone "$AZ" --query Subnet.SubnetId --output text); save PUB_SUBNET "$PUB"; tag "$PUB" public
PRIV=$(aws ec2 create-subnet --vpc-id "$VPC" --cidr-block 10.0.2.0/24 --availability-zone "$AZ" --query Subnet.SubnetId --output text); save PRIV_SUBNET "$PRIV"; tag "$PRIV" private
aws ec2 modify-subnet-attribute --subnet-id "$PUB" --map-public-ip-on-launch

IGW=$(aws ec2 create-internet-gateway --query InternetGateway.InternetGatewayId --output text); save IGW "$IGW"; tag "$IGW" igw
aws ec2 attach-internet-gateway --internet-gateway-id "$IGW" --vpc-id "$VPC"

# public route table: default route to the IGW. Private route table: NO route to the IGW.
RT_PUB=$(aws ec2 create-route-table --vpc-id "$VPC" --query RouteTable.RouteTableId --output text); save RT_PUB "$RT_PUB"; tag "$RT_PUB" public-rt
aws ec2 create-route --route-table-id "$RT_PUB" --destination-cidr-block 0.0.0.0/0 --gateway-id "$IGW" >/dev/null
aws ec2 associate-route-table --route-table-id "$RT_PUB" --subnet-id "$PUB" >/dev/null
RT_PRIV=$(aws ec2 create-route-table --vpc-id "$VPC" --query RouteTable.RouteTableId --output text); save RT_PRIV "$RT_PRIV"; tag "$RT_PRIV" private-rt
aws ec2 associate-route-table --route-table-id "$RT_PRIV" --subnet-id "$PRIV" >/dev/null

# security group: 80 from anywhere, 22 only from the admin IP, NO rule for 5432
SG=$(aws ec2 create-security-group --group-name "$TAG-app-sg" --description "inventory app" --vpc-id "$VPC" --query GroupId --output text); save SG "$SG"; tag "$SG" app-sg
aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port 80 --cidr 0.0.0.0/0 >/dev/null
aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port 22 --cidr "$ADMIN_CIDR" >/dev/null

KEY="$TAG-key"
aws ec2 create-key-pair --key-name "$KEY" --query KeyMaterial --output text > "$(dirname "$0")/$KEY.pem"
chmod 400 "$(dirname "$0")/$KEY.pem"; save KEY_NAME "$KEY"

AMI=$(aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query Parameter.Value --output text 2>/dev/null || true)
if [ -z "$AMI" ] || [ "$AMI" = "None" ]; then   # fallback if the lab blocks SSM parameters
  AMI=$(aws ec2 describe-images --owners amazon --filters 'Name=name,Values=al2023-ami-2023*-x86_64' 'Name=state,Values=available' \
        --query 'sort_by(Images,&CreationDate)[-1].ImageId' --output text)
fi
echo "Using AMI $AMI"
INST=$(aws ec2 run-instances --image-id "$AMI" --instance-type t3.micro --key-name "$KEY" \
  --subnet-id "$PUB" --security-group-ids "$SG" --iam-instance-profile Name=LabInstanceProfile \
  --block-device-mappings 'DeviceName=/dev/xvda,Ebs={VolumeSize=8,VolumeType=gp3}' \
  --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$TAG-ec2},{Key=Project,Value=$TAG}]" \
  --query 'Instances[0].InstanceId' --output text); save INSTANCE "$INST"
aws ec2 wait instance-running --instance-ids "$INST"
IP=$(aws ec2 describe-instances --instance-ids "$INST" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
echo "Instance $INST is running at $IP (AZ $AZ). Next: ssh -i aws/$KEY.pem ec2-user@$IP"
