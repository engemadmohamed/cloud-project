# Mohamed Mosad (23101471) - Automation and cost

GitHub account: MosadCreates

## Contribution log

| Task | Date | Commit / evidence |
|---|---|---|
| Milestone B: created the VPC, subnets, security group and EC2 instance in my Learner Lab with `aws/01_network_and_ec2.sh`, listed them with `aws/02_describe_evidence.sh`, took the CloudShell screenshots, and removed everything afterwards with `aws/99_cleanup.sh` | 2026-12-14 | `Milestone_B/evidence/aws_vpc_ec2.txt`; `Milestone_B/evidence/screenshots/B_cloudshell_1_network_and_ec2_run.png`, `B_cloudshell_2_subnets_and_route_tables.png`, `B_cloudshell_3_security_group_and_instance.png` |
| Milestone C: built and deployed the final environment in my Learner Lab with `aws/01_network_and_ec2.sh`, `aws/03_ebs_s3_setup.sh` and `aws/05_deploy_app.sh`; re-ran `05_deploy_app.sh` after finding that an old zip had been deployed | 2026-12-14 | `evidence/aws_vpc_ec2.txt` |
| Ran the test scripts in CloudShell and saved their output: `07_cli_operations.sh`, `08_iam_tests.sh`, `09_network_tests.sh`, `06_snapshot_restore.sh` (resumed after the first attempt mounted the wrong disk), `10_persistence_and_failure.sh`, `11_crash_restart.sh`, `12_stop_start_test.sh`. Reported each script error so it could be fixed. | 2026-12-14 | `evidence/aws_cli_operations.txt`, `iam_tests.txt`, `network_tests.txt`, `ebs_snapshot_restore.txt`, `persistence_and_failure.txt`, `crash_restart.txt`, `ec2_stop_start.txt` |
| Used the deployed application on EC2 (added items with photos, exported the report twice to create two S3 versions) and took the application and console screenshots (EC2, security group, VPC, subnets, route tables, EBS volume and snapshot, S3 versions, versioning, Block Public Access, lab credit) | 2026-12-14 | `evidence/screenshots/` (T1, T4 and R1 to R8 files) |
| Created the GitHub repository and published the project to it | 2026-12-14 | commit `53edcd5` |

## AI-assistance statement (one sentence)

I personally ran the AWS scripts for Milestones B and C in my own Learner Lab (CloudShell), collected the evidence files and console screenshots and created the GitHub repository, and I can explain the AWS setup, the CLI report script, the cost table and the cleanup, while the scripts and documents were drafted with an AI assistant.
