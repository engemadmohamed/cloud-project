# Emadaldin Mohamed Emad Aref (23101425) - Identity and storage

## Contribution log

| Task | Date | Commit / evidence |
|---|---|---|
| Reviewed the IAM permission matrix for LabRole, the lab user, and the deployed app (drafted for the team), and can explain the least-privilege choices | 2026-12-14 | `docs/iam_permission_matrix.md`; `evidence/iam_tests.txt`; `evidence/labrole_policy_denied.txt` |
| Reviewed and practised the `aws/08_iam_tests.sh` flow: EC2 identity as `assumed-role/LabRole`, no access keys on the server, S3 list/put/get allowed, `iam:CreateUser` denied | 2026-12-14 | `aws/08_iam_tests.sh`; `evidence/iam_tests.txt` |
| Reviewed the EBS snapshot and restore flow: snapshot `snap-0455300efccbaf4dd` restored to a new volume, marker file and PostgreSQL files confirmed in the evidence, restored volume deleted afterwards | 2026-12-14 | `aws/06_snapshot_restore.sh`; `evidence/ebs_snapshot_restore.txt` |
| Reviewed the S3 protection and sharing setup: versioning Enabled, Block Public Access On, two versions of `reports/low-stock.csv`, and 300 s presigned URLs from the app | 2026-12-14 | `app/storage.py`; `evidence/aws_cli_operations.txt`; `evidence/offline_s3_logic_test.txt`; `evidence/screenshots/R5_s3_versioning.png`; `evidence/screenshots/R5_s3_versions.png`; `evidence/screenshots/R5_s3_block_public_access.png` |
| Reviewed the live console evidence for EC2 Volumes, EC2 Snapshots, and S3 `reports/` (with Show versions on) and can explain where each item is shown | 2026-12-14 | `evidence/screenshots/R4_ebs_volume.png`; `evidence/screenshots/R4_ebs_snapshot.png`; `evidence/screenshots/R5_s3_versions.png` |

## AI-assistance statement (one sentence)

I reviewed and practised the IAM, EBS snapshot/restore, and S3 versioning/presigned-URL flows using the team's lab evidence, and I can explain LabRole vs IAM users/access keys, least privilege, EBS vs S3, snapshot restore, and short-lived presigned URLs.
