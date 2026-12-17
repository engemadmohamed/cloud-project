#!/usr/bin/env bash
# T3 persistence + T8 operational failure and recovery (R4 / R6 / R8). Runs on the server over SSH.
#  T3: count the items, recreate the containers (down + up, volumes kept), count again.
#  T8a: stop the app container (simulated failure) -> app unreachable -> diagnose -> recover.
#  (the automatic-restart test is in 11_crash_restart.sh)
# Output: evidence/persistence_and_failure.txt
set -uo pipefail
source "$(dirname "$0")/lib.sh"
{
echo "== date $(date -u +%FT%TZ)"
"${SSH[@]}" 'bash -s' <<'REMOTE'
cd ~/inventory
# </dev/null is important: without it docker eats the rest of this script from ssh's stdin
count() { sudo docker compose exec -T db psql -U inventory -d inventory -t -A -c "select count(*) from items" </dev/null; }
wait_healthy() { for i in $(seq 1 30); do [ "$(sudo docker inspect -f '{{.State.Health.Status}}' inventory-app-1 2>/dev/null)" = healthy ] && return 0; sleep 3; done; return 1; }

echo; echo "######## T3: data survives container recreation"
echo "items before: $(count)"
echo "db files live on the EBS volume:"; df -h /data | tail -1; sudo ls /data/postgres | head -3
sudo docker compose down
echo "containers removed:"; sudo docker ps -a --format '{{.Names}}' | grep -c inventory || true
sudo docker compose up -d && wait_healthy
echo "items after recreation: $(count)"

echo; echo "######## T8a: simulated failure (container stopped)"
sudo docker stop inventory-app-1 >/dev/null
echo "--- symptom: health check from the server"; curl -s -m 5 -o /dev/null -w 'HTTP %{http_code}\n' localhost/health || echo "app unreachable"
echo "--- diagnosis: docker ps -a"; sudo docker ps -a --filter name=inventory --format 'table {{.Names}}\t{{.Status}}'
echo "--- diagnosis: last log lines"; sudo docker logs --tail 5 inventory-app-1
echo "--- recovery: docker compose up -d"; sudo docker compose up -d && wait_healthy
curl -s localhost/health; echo
sudo docker ps --filter name=inventory --format 'table {{.Names}}\t{{.Status}}'

echo; echo "######## resource usage after recovery"
sudo docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'
REMOTE
} 2>&1 | tee "$EVID/persistence_and_failure.txt"
