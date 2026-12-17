# Mohamed Essam Mohamed (21100810) - Solution architect / researcher

## Contribution log

| Task | Date | Commit / evidence |
|---|---|---|
| Reviewed the architecture diagram and its six data flows against the deployment evidence | 2026-12-14 | `report/architecture_diagram.png`; `evidence/aws_vpc_ec2.txt`; `evidence/network_tests.txt` |
| Reviewed the three design decision records and checked their measured numbers against the evidence files | 2026-12-14 | `docs/decisions/`; `evidence/docker_image_comparison.txt`; `evidence/ebs_snapshot_restore.txt`; `evidence/aws_cli_operations.txt` |
| Integration review: compared the proposal with the built system (HTTPS on 443 not implemented) and checked the recovery risk of the database password stored in `.env` on the root disk | 2026-12-14 | `compose.yaml`; `aws/05_deploy_app.sh` |

## AI-assistance statement (one sentence)

I personally reviewed the architecture diagram, the three decision records and their evidence files (drafted with AI assistance), and I can explain the data flows, the public/private subnet choice, EBS vs S3 and the image build comparison.
