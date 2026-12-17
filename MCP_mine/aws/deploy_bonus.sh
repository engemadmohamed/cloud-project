#!/usr/bin/env bash
# Run in CloudShell after the core Milestone_C deployment.
# usage: bash aws/deploy_bonus.sh <path-to-Milestone_C/aws> <name>   (name = your DuckDNS subdomain)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CORE="$(cd "${1:?path to Milestone_C/aws}" && pwd)"
NAME="${2:?DuckDNS subdomain}"
source "$CORE/state.env"
export AWS_DEFAULT_REGION="$REGION"
IP=$(aws ec2 describe-instances --instance-ids "$INSTANCE" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
read -rsp "DuckDNS token: " DUCK; echo
read -rsp "Gemini API key: " GEMINI; echo
[ "$(curl -s "https://www.duckdns.org/update?domains=$NAME&token=$DUCK&ip=$IP")" = OK ] || { echo "DuckDNS update failed"; exit 1; }
MYIP="$(curl -s https://checkip.amazonaws.com)/32"
aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP" >/dev/null 2>&1 || true
for p in 80 443; do
  aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port $p --cidr 0.0.0.0/0 >/dev/null 2>&1 || true
done
SSH=(ssh -i "$CORE/$KEY_NAME.pem" -o StrictHostKeyChecking=accept-new "ec2-user@$IP")
tar czf - -C "$HERE" --exclude=.env --exclude=aws --exclude=tests . | "${SSH[@]}" 'mkdir -p ~/inventory && tar xzf - -C ~/inventory'
printf '%s\n%s\n' "$GEMINI" "$NAME.duckdns.org" | "${SSH[@]}" 'set -e; cd ~/inventory
  read -r key; read -r domain
  [ -f .env ] || { echo "deploy the core project first"; exit 1; }
  sed -i "/^GEMINI_API_KEY=/d;/^MCP_DOMAIN=/d" .env
  printf "GEMINI_API_KEY=%s\nMCP_DOMAIN=%s\n" "$key" "$domain" >> .env
  grep -q "^API_TOKENS=" .env || echo "API_TOKENS=staff1:$(openssl rand -hex 24),manager1:$(openssl rand -hex 24)" >> .env
  chmod 600 .env
  sudo docker compose -f compose.yaml -f compose.bonus.yaml up -d --build'
echo "URL: https://$NAME.duckdns.org/mcp"
echo "Tokens: on the server, run: grep API_TOKENS ~/inventory/.env"
