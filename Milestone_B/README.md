# Inventory Manager - Cloud Project (Milestone B)

A small web app for a department store room. Staff add items (quantity, location, photo) and change
stock; managers search the stock and download a low-stock CSV report.
Flask + PostgreSQL, run with Docker Compose.

## Folder layout

| Path | What it is |
|---|---|
| `app/` | Flask application (`app.py`, `storage.py`, templates, CSS) |
| `Dockerfile`, `compose.yaml`, `.dockerignore`, `.env.example` | Container setup |
| `tests/vertical_slice.py` | Automated check of the Milestone B vertical slice |
| `aws/` | Scripts that create the VPC / subnets / security group / EC2 and clean up |
| `docs/risks_and_restrictions.md` | Remaining restrictions and technical risks |
| `docs/demo_script.md` | Short script for presenting this checkpoint |
| `evidence/` | `local_system_running.txt` (containers healthy, 13/13 test), `local_vertical_slice_test.txt`, `aws_vpc_ec2.txt` (VPC/EC2 listing), `screenshots/B_cloudshell_*.png` (CloudShell screenshots of the same run) |

## Run locally

Prerequisites: Docker Desktop (with Compose), Python 3 for the test script.

```powershell
copy .env.example .env      # then replace every CHANGE_ME value in .env
docker compose up -d --build
docker compose ps           # both services should become "healthy"
```

Open http://localhost:8080 and log in as `staff1` (password = `STAFF_PASSWORD` in `.env`) or
`manager1` (`MANAGER_PASSWORD`). The first start creates the tables and a few synthetic sample items.

Stop with `docker compose down` (data is kept in Docker volumes). Add `-v` to delete the data too.

## Test

```powershell
python tests\vertical_slice.py
```

Creates an item with a photo, retrieves it, changes the quantity, checks the CSV report, the
manager/staff permissions and that port 5432 is not reachable from the host.

## Design notes

* The database service has **no `ports:` entry**: it is only reachable from the app over the Compose network.
* `DB_DATA_PATH` and `UPLOAD_PATH` in `.env` switch the storage from Docker named volumes to bind mounts.
  On EC2 they will point at the mounted EBS volume (`/data/postgres`, `/data/uploads`).
* Dockerfile: multi-stage build (build tools stay out of the final image), non-root user, health check.
* The app validates input on the server, uses a CSRF token on every POST and a random file name for uploads.

## AWS (EC2 / VPC)

```bash
bash aws/01_network_and_ec2.sh      # creates VPC, subnets, IGW, route tables, security group, EC2
bash aws/02_describe_evidence.sh    # saves the evidence to evidence/aws_vpc_ec2.txt
bash aws/99_cleanup.sh              # deletes everything the first script created
```

Run them with the Learner Lab temporary credentials in the environment. Never commit credentials.
**Status: run successfully in the Learner Lab (CloudShell, us-east-1) on 2026-12-14; `99_cleanup.sh` was run afterwards.**

## Status

| Milestone B item | Status |
|---|---|
| Working local multi-container system | Done, tested (13/13 checks in `evidence/local_vertical_slice_test.txt`) |
| Dockerfile and Compose file | Done |
| Vertical slice (create and retrieve) | Done locally |
| EC2/VPC evidence | Done: scripts ran in the Learner Lab on 2026-12-14, output in `evidence/aws_vpc_ec2.txt`, resources cleaned up afterwards |
| Photos in S3, EBS volume, snapshots, IAM tests | Milestone C |

