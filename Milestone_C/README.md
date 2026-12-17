# Inventory Manager - Cloud Computing Project (Milestone C)

Repository: https://github.com/MosadCreates/cloud_project (Milestone C is the `Milestone_C/` folder)

A small web app for a department store room, deployed on AWS with Docker Compose.
Staff add items (quantity, location, photo) and change stock; managers search the stock and download a low-stock CSV report.

Stack: Flask + PostgreSQL in two containers on one EC2 instance, database files on a separate EBS volume,
photos and reports in a versioned, private S3 bucket (presigned URLs), instance role instead of access keys.

## Contents
| Path | What it is |
|---|---|
| `app/` | Flask app: `app.py`, `storage.py` (local or S3 backend), templates, CSS |
| `Dockerfile`, `compose.yaml`, `.dockerignore`, `.env.example`, `requirements.txt` | Container setup |
| `aws/` | Scripts for AWS (run in CloudShell), numbered in running order |
| `tests/` | `vertical_slice.py` (local app test), `test_s3_storage.py` (offline S3 logic test) |
| `experiments/` | The three Dockerfile variants used for the image comparison |
| `docs/` | IAM matrix, three decision records, cost + cleanup, test report, contribution log, AI declaration |
| `evidence/` | Outputs of every test (see `docs/test_report.md`) |

## Prerequisites
* Local: Docker Desktop with Compose, Python 3 (only for the test scripts).
* AWS: an AWS Academy Learner Lab (us-east-1). Everything is run from CloudShell with the lab's temporary credentials. Never commit credentials.

## Run locally
```powershell
copy .env.example .env          # replace every CHANGE_ME value
docker compose up -d --build
docker compose ps               # both services become "healthy"
python tests\vertical_slice.py  # 13 checks
```
Open http://localhost:8080. Users: `staff1` (password `STAFF_PASSWORD` from `.env`), `manager1` (`MANAGER_PASSWORD`).
Locally `STORAGE_BACKEND=local`, so photos are kept in a Docker volume. Stop with `docker compose down` (add `-v` to delete data).

## Deploy to AWS
Zip this folder (without `.env`), upload it in CloudShell (Actions > Upload file), unzip, `cd aws`, then:

| Step | Command | What it does |
|---|---|---|
| 1 | `export ADMIN_CIDR="<your PC IP>/32"` | SSH allowed only from your IP |
| 2 | `bash 01_network_and_ec2.sh` | VPC 10.0.0.0/16, public and private subnet, route tables, Internet Gateway, security group, key pair, EC2 t3.micro with LabInstanceProfile |
| 3 | `bash 03_ebs_s3_setup.sh` | 8 GB EBS data volume attached; S3 bucket with versioning and Block Public Access |
| 4 | `bash 05_deploy_app.sh` | Installs Docker, formats and mounts EBS at `/data`, copies the project, creates `.env` **on the server** with random secrets, starts the stack on port 80. Logins are saved to `aws/app_logins.txt` (not in Git) |
| 5 | `bash 02_describe_evidence.sh` | VPC / subnet / route / security group / instance evidence |

Open `http://<EC2 public IP>`. The public IP changes every time the instance is stopped and started. After a restart run `bash 05_deploy_app.sh` again or just open the new IP (containers restart by themselves).
The 4-hour lab session limit stops the instance; EBS and S3 data stay.

## Tests (run after deployment)
| Script | Test | Output file |
|---|---|---|
| `07_cli_operations.sh` | T7 AWS CLI status report (EC2, EBS, S3) | `evidence/aws_cli_operations.txt` |
| `08_iam_tests.sh` | T6 IAM: role identity, allowed S3, denied `iam:CreateUser` | `evidence/iam_tests.txt` |
| `09_network_tests.sh` | T6 network: 2 allowed, 3 blocked paths | `evidence/network_tests.txt` |
| `06_snapshot_restore.sh` | T5 snapshot and restore | `evidence/ebs_snapshot_restore.txt` |
| `10_persistence_and_failure.sh` | T3 persistence, T8 failure and recovery | `evidence/persistence_and_failure.txt` |
| `11_crash_restart.sh` | T8 crash and automatic restart | `evidence/crash_restart.txt` |
| `12_stop_start_test.sh` | T3 EC2 stop/start | `evidence/ec2_stop_start.txt` |

Resume a failed snapshot test: `SNAP=snap-... RVOL=vol-... bash 06_snapshot_restore.sh`.
The full list with goals, expected and actual results is in `docs/test_report.md`.

## Troubleshooting
| Symptom | Cause / fix |
|---|---|
| Docker says `CACHED` for everything after a redeploy | The old zip is still in CloudShell. `rm ~/Milestone_C.zip`, upload again, check with `unzip -l` |
| `Not Found` page | The address is not a page. Use `/` or `/items/<number>` |
| App unreachable after restart | New public IP: `aws ec2 describe-instances ...` or check the console; wait 1 minute for containers |
| `bash: 01_...sh: state.env already exists` | A previous run was not cleaned up. Run `99_cleanup.sh` or continue with the existing resources |
| SSH timeout from CloudShell | CloudShell's IP is not in the security group. `lib.sh` adds it automatically; rerun the script |
| Lab session ended | Start the lab, start the instance, run `bash 05_deploy_app.sh` |

## Teardown (when completely finished)
```bash
cd ~/Milestone_C/aws && bash 99_cleanup.sh
```
Deletes the instance, volumes, snapshots, the S3 bucket with all its versions, and the network. Then verify in the console (see `docs/cost_estimate.md`).

## Security notes
* No credentials in the repository: `.env`, `*.pem`, `aws/state.env`, `aws/app_logins.txt` are in `.gitignore`.
* Database port is never published; the security group has no rule for 5432.
* The app uses the instance role for S3; presigned URLs expire after 5 minutes.
* All data in the project is synthetic.

## Status
Core requirements R1-R8 have working evidence in `evidence/` (tests T1-T8, console screenshots), the architecture diagram and the
technical report are in `report/`. Still open before the final submission: each member's rows in the contribution log and the AI declaration,
the cost figures checked in the AWS Pricing Calculator (link to add in `docs/cost_estimate.md`), and the cleanup (`aws/99_cleanup.sh`),
which is run after the demonstration and recorded in `docs/cost_estimate.md`.
The optional AI-agent/MCP extension is **not implemented**.
