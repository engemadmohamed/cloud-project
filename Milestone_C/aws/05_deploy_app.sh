#!/usr/bin/env bash
# Milestone C - deploy the Compose stack to the EC2 instance (run in CloudShell).
# Needs: the whole Milestone_C folder uploaded to CloudShell, aws/state.env, the .pem key.
# What it does: opens SSH for THIS shell's IP, bootstraps the server (Docker + EBS mount),
# copies the project, creates a .env ON THE SERVER with random secrets, starts the stack.
# Re-runnable: after a stop/start of the instance run it again to redeploy and refresh the IP.
set -euo pipefail
cd "$(dirname "$0")"
source state.env
export AWS_DEFAULT_REGION="$REGION"
KEY="./$KEY_NAME.pem"
IP=$(aws ec2 describe-instances --instance-ids "$INSTANCE" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
echo "instance public IP: $IP"

MYIP="$(curl -s https://checkip.amazonaws.com | tr -d '\n')/32"
echo "== allow SSH from this shell ($MYIP)"
aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP" >/dev/null 2>&1 \
  || echo "(rule already exists)"

SSH=(ssh -i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 "ec2-user@$IP")
echo "== wait for SSH"
for i in $(seq 1 30); do "${SSH[@]}" true 2>/dev/null && break; sleep 10; [ "$i" = 30 ] && { echo "SSH never came up"; exit 1; }; done

echo "== bootstrap server (Docker, EBS mount)"
"${SSH[@]}" 'bash -s' < 04_bootstrap_ec2.sh

echo "== copy project"
tar czf /tmp/app.tgz -C .. --exclude=./aws --exclude=./.env --exclude=./evidence --exclude=./tests --exclude=./docs .
scp -i "$KEY" -o StrictHostKeyChecking=accept-new /tmp/app.tgz "ec2-user@$IP:/tmp/app.tgz"

echo "== configure and start"
"${SSH[@]}" "BUCKET=$BUCKET AWS_REGION=$REGION bash -s" <<'REMOTE'
set -euo pipefail
mkdir -p ~/inventory && cd ~/inventory
tar xzf /tmp/app.tgz
if [ ! -f .env ]; then
  r() { openssl rand -hex 12; }
  cat > .env <<EOF
POSTGRES_DB=inventory
POSTGRES_USER=inventory
POSTGRES_PASSWORD=$(r)
SECRET_KEY=$(r)$(r)
STAFF_PASSWORD=$(r)
MANAGER_PASSWORD=$(r)
APP_PORT=80
STORAGE_BACKEND=s3
S3_BUCKET=$BUCKET
AWS_REGION=$AWS_REGION
DB_DATA_PATH=/data/postgres
UPLOAD_PATH=/data/uploads
EOF
  chmod 600 .env
fi
sudo docker compose up -d --build
sleep 20
sudo docker compose ps
curl -s localhost/health; echo
REMOTE

# keep the demo logins on CloudShell only (never in Git)
"${SSH[@]}" "grep -E '^(STAFF|MANAGER)_PASSWORD' ~/inventory/.env" | sed 's/^STAFF_PASSWORD/staff1 password/; s/^MANAGER_PASSWORD/manager1 password/' > app_logins.txt
chmod 600 app_logins.txt
echo
echo "DONE. Open http://$IP  (logins are in aws/app_logins.txt - do not share or commit it)"
