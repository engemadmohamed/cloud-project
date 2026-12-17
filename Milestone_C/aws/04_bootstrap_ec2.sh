#!/usr/bin/env bash
# Milestone C - server bootstrap. Runs ON the EC2 instance (05_deploy_app.sh sends it over SSH).
# 1) installs Docker + the Compose plugin  2) formats (first time only) and mounts the EBS
# volume at /data  3) creates /data/postgres and /data/uploads for the bind mounts.
# Safe to re-run: it never formats a disk that already has a filesystem.
set -euo pipefail

echo "== install Docker, git"
sudo dnf install -y docker git >/dev/null
sudo systemctl enable --now docker
sudo usermod -aG docker ec2-user
if ! docker compose version >/dev/null 2>&1 && ! sudo docker compose version >/dev/null 2>&1; then
  sudo mkdir -p /usr/local/lib/docker/cli-plugins
  sudo curl -fsSL https://github.com/docker/compose/releases/download/v2.29.7/docker-compose-linux-x86_64 \
       -o /usr/local/lib/docker/cli-plugins/docker-compose
  sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
fi
sudo docker compose version

echo "== find the extra EBS disk (the one that is not the root disk)"
ROOT_DISK="/dev/$(lsblk -no PKNAME "$(findmnt -no SOURCE /)")"
DEV=$(lsblk -dpno NAME,TYPE | awk '$2=="disk"{print $1}' | grep -vx "$ROOT_DISK" | head -1)
[ -n "$DEV" ] || { echo "no extra disk found - is the volume attached?"; exit 1; }
echo "data disk: $DEV"

if ! sudo blkid "$DEV" >/dev/null 2>&1; then
  echo "no filesystem yet -> formatting as xfs"
  sudo mkfs.xfs "$DEV"
fi
sudo mkdir -p /data
UUID=$(sudo blkid -s UUID -o value "$DEV")
grep -q "$UUID" /etc/fstab || echo "UUID=$UUID /data xfs defaults,nofail 0 2" | sudo tee -a /etc/fstab >/dev/null
mountpoint -q /data || sudo mount /data
sudo mkdir -p /data/postgres /data/uploads
sudo chown 1000:1000 /data/uploads     # the app container runs as uid 1000 (appuser)
echo "== result"
df -h /data
lsblk
