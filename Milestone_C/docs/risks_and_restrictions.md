# Remaining restrictions and technical risks (Milestone B)

| # | Risk / restriction | Effect on our project | Plan |
|---|---|---|---|
| 1 | Learner Lab session ends after 4 hours | EC2 stops, public IP changes, connector/app offline between sessions | Everything is in Git, deploy is scripted, record the new IP after each restart |
| 2 | IAM user/role/policy creation is blocked | Cannot build our own least-privilege role | Use LabInstanceProfile (LabRole), document its policy, test a denied action (`aws iam create-user`) |
| 3 | No permanent access keys | Cannot embed keys in the app | EC2 instance profile on the server; temporary lab credentials only on our PCs, never committed |
| 4 | Presigned URLs signed with lab credentials expire when the session ends | S3 sharing demo must be done in a live session | Generate the URL shortly before the demo with a short expiry |
| 5 | Snapshot restore or CloudWatch might be blocked | R4 / R8 evidence | Show the error, use the approved alternative (status checks, `docker stats`, logs) |
| 6 | Credit limit / chargeable resources (public IPv4, snapshots, forgotten volumes) | Could run out of credit | Check credit every session, no Elastic IP or NAT without approval, run `aws/99_cleanup.sh` |
| 7 | Database data loss if the DB container is recreated | Lost inventory data | Bind-mount PostgreSQL data to the EBS volume (`DB_DATA_PATH=/data/postgres`); test recreation (T3) |
| 8 | Private subnet has no internet path (no NAT) | Cannot host the Compose stack there | Stack runs in the public subnet; private subnet is created and documented only |
| 9 | Photos are stored in a local folder for now | Not yet using S3 | Milestone C: replace `app/storage.py` with an S3 backend using the instance role |
| 10 | Optional bonus needs a domain, HTTPS on 443 | Cost and setup time | Only after the core works and instructor approval |
