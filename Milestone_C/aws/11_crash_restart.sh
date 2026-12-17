#!/usr/bin/env bash
# T8 (second failure scenario) - crash -> automatic restart by the restart policy.
# The Docker docs say a MANUALLY stopped container is not restarted by the restart policy; in our own
# first test "docker kill" was not restarted either (RestartCount stayed 0). A real crash is simulated
# instead by killing the container's main process from the host with kill -9.
# Output: evidence/crash_restart.txt
set -uo pipefail
source "$(dirname "$0")/lib.sh"
{
echo "== date $(date -u +%FT%TZ)"
"${SSH[@]}" 'bash -s' <<'REMOTE'
cd ~/inventory
wait_healthy() { for i in $(seq 1 30); do [ "$(sudo docker inspect -f '{{.State.Health.Status}}' inventory-app-1 2>/dev/null)" = healthy ] && return 0; sleep 3; done; return 1; }

echo "--- make sure the stack is up first"
sudo docker compose up -d </dev/null && wait_healthy
PID=$(sudo docker inspect -f '{{.State.Pid}}' inventory-app-1)
echo "app container main process (host PID): $PID"
echo "restart policy: $(sudo docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' inventory-app-1)"
echo "restart count before: $(sudo docker inspect -f '{{.RestartCount}}' inventory-app-1)"

echo "--- crash: kill -9 on the main process"
sudo kill -9 "$PID"
sleep 2
echo "state right after the crash:"; sudo docker ps -a --filter name=inventory-app --format '{{.Names}}  {{.Status}}'
wait_healthy && echo "app is healthy again WITHOUT any manual command"
echo "restart count after:  $(sudo docker inspect -f '{{.RestartCount}}' inventory-app-1)"
echo "last log lines of the new run:"; sudo docker logs --tail 3 inventory-app-1
curl -s -m 5 localhost/health; echo
sudo docker ps --filter name=inventory --format 'table {{.Names}}\t{{.Status}}'
REMOTE
} 2>&1 | tee "$EVID/crash_restart.txt"
