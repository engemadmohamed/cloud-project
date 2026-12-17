# Milestone B demonstration script (about 5 minutes)

The project file asks us to present: (1) a working local multi-container system, (2) the initial Dockerfile and Compose file,
(3) evidence of the EC2/VPC setup, (4) a small vertical slice where a request reaches the app and data is created or retrieved,
(5) the remaining access restrictions and technical risks.

## Before the slot
```powershell
cd Milestone_B
copy .env.example .env      # first time only: replace every CHANGE_ME value
docker compose up -d --build
docker compose ps           # both services "healthy"
```
Passwords for `staff1` and `manager1` are `STAFF_PASSWORD` and `MANAGER_PASSWORD` in `.env` (do not show the file).

## 1. Working local multi-container system (1 min)
* `docker compose ps`: two services, `app` (Flask + gunicorn) and `db` (PostgreSQL 16), both healthy.
* Point out: the `db` line shows `5432/tcp` only, no `0.0.0.0:...` mapping, so the database is not published to the host.
* Evidence file: `evidence/local_system_running.txt`.

## 2. Dockerfile and Compose file (1 min)
* `Dockerfile`: multi-stage, slim base image, non-root user, health check that calls `/health`.
* `compose.yaml`: two services, `depends_on` with `service_healthy`, restart policy, environment from `.env` (template in `.env.example`), a named volume for the database, no published database port.
* `.dockerignore` keeps `.env` and test files out of the image.

## 3. Vertical slice: request reaches the app, data is created and retrieved (1.5 min)
1. Open http://localhost:8080 and log in as `staff1`.
2. **Add item**: name, category, quantity, location and a photo, then save. The item page shows the data and the photo.
3. Go back to the list, search for the item name: it is found (data retrieved).
4. Change the quantity (**Apply**) and click **Low-stock report (CSV)**.
5. Log in as `manager1`: no **Add item** link.
6. Automated version of the same checks: `python tests\vertical_slice.py` (13 of 13 passed, `evidence/local_vertical_slice_test.txt`).

## 4. Evidence of EC2/VPC setup (1 min)
* File: `evidence/aws_vpc_ec2.txt`, produced by `aws/02_describe_evidence.sh` after `aws/01_network_and_ec2.sh` in the Learner Lab (us-east-1).
* Screenshots of the same run in CloudShell: `evidence/screenshots/B_cloudshell_1_network_and_ec2_run.png` (identity, running script 01 to the instance IP, starting script 02), `B_cloudshell_2_subnets_and_route_tables.png` and `B_cloudshell_3_security_group_and_instance.png`.
* Show: VPC 10.0.0.0/16; public subnet 10.0.1.0/24 and private subnet 10.0.2.0/24; the private route table has **only the local route** while the public one also has `0.0.0.0/0`; the security group has port 80 and a single admin IP on port 22 and **no rule for 5432**; one t3.micro instance with LabInstanceProfile attached.
* That environment was deleted afterwards with `aws/99_cleanup.sh`, so the scripts can rebuild it in a few minutes.

## 5. Remaining restrictions and technical risks (0.5 min)
Open `docs/risks_and_restrictions.md` and name the main ones: 4-hour lab sessions (IP changes, instance stops); IAM creation blocked (we use LabInstanceProfile); snapshot restore or CloudWatch may be blocked; credit and hidden charges; database data on EBS still to be done; photos are stored locally for now and move to S3 in Milestone C.

## Not part of Milestone B (say it if asked)
S3, the EBS volume and snapshots, the IAM tests and the full T1-T8 test set are Milestone C. In Milestone B the app was run locally; only the network and the EC2 instance were created on AWS.
