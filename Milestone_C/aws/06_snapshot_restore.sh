#!/usr/bin/env bash
# T5 / R4 - EBS snapshot and restore test.
# 1) write a marker file on the data volume  2) snapshot the volume  3) create a NEW volume from the
# snapshot and attach it  4) mount it read-only and show that the marker file and the database files
# are there  5) detach and delete the restored volume (the snapshot is kept for the report).
# Output: evidence/ebs_snapshot_restore.txt.  If the lab blocks a step the error is printed: send it to
# the instructor as the "blocker" and use the approved alternative.
set -euo pipefail
source "$(dirname "$0")/lib.sh"
# Resume after a failed run:  SNAP=snap-... RVOL=vol-... bash 06_snapshot_restore.sh
# (re-uses the existing snapshot / already attached restored volume instead of creating new ones)
SNAP="${SNAP:-}"; RVOL="${RVOL:-}"
exec > >(tee -a "$EVID/ebs_snapshot_restore.txt") 2>&1      # -a: keep the output of earlier attempts
echo "== date $(date -u +%FT%TZ)  volume=$VOLUME  instance=$INSTANCE  resume: SNAP=${SNAP:-no} RVOL=${RVOL:-no}"

if [ -z "$SNAP" ]; then
  echo "== 1. marker file on the data volume"
  "${SSH[@]}" 'echo "restore-test written $(date -u +%FT%TZ)" | sudo tee /data/restore-test.txt; sync'

  echo "== 2. create snapshot"
  SNAP=$(aws ec2 create-snapshot --volume-id "$VOLUME" --description "inventory-mgr data backup" \
    --tag-specifications 'ResourceType=snapshot,Tags=[{Key=Project,Value=inventory-mgr}]' --query SnapshotId --output text)
  echo "snapshot $SNAP (waiting until completed)"
  aws ec2 wait snapshot-completed --snapshot-ids "$SNAP"
fi
aws ec2 describe-snapshots --snapshot-ids "$SNAP" --query 'Snapshots[0].{Id:SnapshotId,State:State,Size:VolumeSize,Started:StartTime}' --output table
grep -q '^SNAPSHOT=' state.env || echo "SNAPSHOT=$SNAP" >> state.env

# never leave the restored volume behind, even if a later step fails
cleanup_restored() {
  [ -n "${RVOL:-}" ] || return 0
  echo "== cleanup: detach and delete restored volume $RVOL (snapshot is kept)"
  aws ec2 detach-volume --volume-id "$RVOL" >/dev/null 2>&1 || true
  aws ec2 wait volume-available --volume-ids "$RVOL" 2>/dev/null || true
  aws ec2 delete-volume --volume-id "$RVOL" >/dev/null 2>&1 && echo "restored volume deleted" || echo "could not delete $RVOL - delete it by hand"
}
trap cleanup_restored EXIT

if [ -z "$RVOL" ]; then
  echo "== 3. restore: new volume from the snapshot"
  RVOL=$(aws ec2 create-volume --snapshot-id "$SNAP" --availability-zone "$AZ" --volume-type gp3 \
    --tag-specifications 'ResourceType=volume,Tags=[{Key=Name,Value=inventory-mgr-restored},{Key=Project,Value=inventory-mgr}]' \
    --query VolumeId --output text)
  aws ec2 wait volume-available --volume-ids "$RVOL"
  aws ec2 attach-volume --volume-id "$RVOL" --instance-id "$INSTANCE" --device /dev/sdg >/dev/null
  aws ec2 wait volume-in-use --volume-ids "$RVOL"
fi
echo "restored volume $RVOL is attached as /dev/sdg"
sleep 5

echo "== 4. mount the restored volume read-only and check the data"
"${SSH[@]}" 'bash -s' <<'REMOTE'
set -euo pipefail
ROOT_DISK="/dev/$(lsblk -no PKNAME "$(findmnt -no SOURCE /)")"
DATA_DISK="$(findmnt -no SOURCE /data)"        # /data is a whole disk without partitions
NEW=$(lsblk -dpno NAME,TYPE | awk '$2=="disk"{print $1}' | grep -vx "$ROOT_DISK" | grep -vx "$DATA_DISK" | head -1)
[ -n "$NEW" ] || { echo "restored disk not found"; exit 1; }
echo "root disk: $ROOT_DISK   data disk: $DATA_DISK   restored disk: $NEW"
sudo mkdir -p /mnt/restore
sudo mount -o ro,nouuid "$NEW" /mnt/restore      # nouuid: the copy has the same XFS UUID as the original
echo "--- marker file on the RESTORED volume:"; cat /mnt/restore/restore-test.txt
echo "--- database files on the RESTORED volume:"; sudo ls /mnt/restore/postgres | head -5
sudo umount /mnt/restore
REMOTE

echo "RESULT: snapshot $SNAP restored to volume $RVOL and the data was verified"
echo "== 5. the restored volume is now detached and deleted by the cleanup step below"
