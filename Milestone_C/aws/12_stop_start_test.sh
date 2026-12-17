#!/usr/bin/env bash
# R4 / T3 - EC2 stop/start test: does the data survive, and does the stack come back by itself?
#  1) count items, note the public IP   2) STOP the instance   3) START it   4) record the NEW public IP
#  5) check that /data is mounted again, the containers restarted on their own and the item count is the same
# The EBS volume and the S3 bucket are not touched by a stop/start. The root volume and /data persist.
# Takes about 3-5 minutes. Output: evidence/ec2_stop_start.txt
set -uo pipefail
source "$(dirname "$0")/lib.sh"
{
echo "== date $(date -u +%FT%TZ)  instance=$INSTANCE"
OLD_IP="$IP"
BEFORE=$("${SSH[@]}" "cd ~/inventory && sudo docker compose exec -T db psql -U inventory -d inventory -t -A -c 'select count(*) from items' </dev/null")
echo "before stop: public IP $OLD_IP, items in the database: $BEFORE"
"${SSH[@]}" 'df -h /data | tail -1'

echo; echo "== stopping the instance"
aws ec2 stop-instances --instance-ids "$INSTANCE" --query 'StoppingInstances[0].CurrentState.Name' --output text
aws ec2 wait instance-stopped --instance-ids "$INSTANCE"
aws ec2 describe-instances --instance-ids "$INSTANCE" --query 'Reservations[0].Instances[0].{State:State.Name,PublicIp:PublicIpAddress}' --output table
echo "volume while the instance is stopped (data volume still exists, still attached):"
aws ec2 describe-volumes --volume-ids "$VOLUME" --query 'Volumes[0].{Id:VolumeId,State:State,Attached:Attachments[0].InstanceId}' --output table

echo; echo "== starting the instance"
aws ec2 start-instances --instance-ids "$INSTANCE" --query 'StartingInstances[0].CurrentState.Name' --output text
aws ec2 wait instance-running --instance-ids "$INSTANCE"
NEW_IP=$(aws ec2 describe-instances --instance-ids "$INSTANCE" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
echo "public IP before: $OLD_IP   public IP now: $NEW_IP   ($([ "$OLD_IP" = "$NEW_IP" ] && echo same || echo CHANGED))"
SSH2=(ssh -i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 "ec2-user@$NEW_IP")
for i in $(seq 1 30); do "${SSH2[@]}" true 2>/dev/null && break; sleep 10; done

echo; echo "== after the restart (nothing was started by hand)"
sleep 30
"${SSH2[@]}" 'df -h /data | tail -1; echo "uptime: $(uptime -p)"; sudo docker ps --format "table {{.Names}}\t{{.Status}}"'
AFTER=$("${SSH2[@]}" "cd ~/inventory && sudo docker compose exec -T db psql -U inventory -d inventory -t -A -c 'select count(*) from items' </dev/null")
echo "items after restart: $AFTER (before: $BEFORE)"
curl -s -m 8 "http://$NEW_IP/health"; echo
[ "$BEFORE" = "$AFTER" ] && echo "RESULT: data survived the EC2 stop/start" || echo "RESULT: DATA MISMATCH"
echo "NOTE: the app is now at http://$NEW_IP  (the public IP changed after the restart: record it)"
} 2>&1 | tee "$EVID/ec2_stop_start.txt"
