#!/usr/bin/env bash
# T6 / R2 - network boundary tests: 2 allowed paths and 3 blocked paths.
#  ALLOWED 1: browser/CloudShell -> app on port 80          (curl /health)
#  ALLOWED 2: app container -> database over the Compose network
#  BLOCKED 1: internet -> database port 5432 on the public IP (no security-group rule)
#  BLOCKED 2: SSH from a source that is NOT authorised (we temporarily remove this CloudShell's rule)
#  BLOCKED 3: database port is not published on the host (docker port / ss)
# The SSH rule for this CloudShell is always put back at the end. Output: evidence/network_tests.txt
set -uo pipefail
source "$(dirname "$0")/lib.sh"
restore_rule() { aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP" >/dev/null 2>&1; }
trap restore_rule EXIT
{
echo "== date $(date -u +%FT%TZ)  target $IP"
echo "== security group rules (note: no 5432)"
aws ec2 describe-security-groups --group-ids "$SG" --query 'SecurityGroups[0].IpPermissions[].{Port:FromPort,Cidr:IpRanges[].CidrIp}' --output json

echo; echo "== ALLOWED 1: curl http://$IP/health"
curl -s -m 8 -w '\nHTTP %{http_code}\n' "http://$IP/health"

echo; echo "== ALLOWED 2: app container -> db:5432 over the Compose network"
"${SSH[@]}" 'cd ~/inventory && sudo docker compose exec -T app python -c "import socket; socket.create_connection((\"db\",5432),3); print(\"connected to db:5432\")"'

echo; echo "== BLOCKED 1: $IP:5432 from the internet (expect timeout)"
if timeout 6 bash -c "exec 3<>/dev/tcp/$IP/5432" 2>/dev/null; then echo "RESULT: UNEXPECTEDLY OPEN"; else echo "RESULT: blocked (connection timed out / refused) - as expected"; fi

echo; echo "== BLOCKED 3: is 5432 published on the host? (expect nothing listening on 5432)"
"${SSH[@]}" 'sudo ss -ltn | grep -c ":5432 " || true; sudo docker port inventory-db-1 || echo "(no published ports for the db container)"'

echo; echo "== BLOCKED 2: SSH from an unauthorised source"
aws ec2 revoke-security-group-ingress --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP" >/dev/null 2>&1
echo "removed SSH rule for $MYIP, waiting 5 s"; sleep 5
if timeout 12 ssh -i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=8 -o BatchMode=yes "ec2-user@$IP" true 2>/dev/null; then
  echo "RESULT: UNEXPECTEDLY ALLOWED"
else
  echo "RESULT: blocked (SSH timed out) - as expected"
fi
restore_rule && echo "SSH rule for $MYIP restored"
} 2>&1 | tee "$EVID/network_tests.txt"
