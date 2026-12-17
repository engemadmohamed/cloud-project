# Decision 1: Where should each kind of data be stored?

**Decision question:** Where should the database files, the item photos and the exported reports be stored?

## Alternatives
| Option | Description |
|---|---|
| A. Everything on the EBS volume | Database, photos and reports all in folders on `/data` (bind mounts). |
| B. Database on EBS, photos and reports on S3 | PostgreSQL files on the EBS volume; photos and the CSV report in an S3 bucket with versioning. |

(Putting the database files on S3 is not a real option: PostgreSQL needs a normal file system with fast random writes.)

## Criteria
Access pattern, sharing with users, durability/versioning, recovery, effort, cost.

## Sources
1. AWS, "What is Amazon EBS?" https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html
2. AWS, "What is Amazon S3?" https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html
3. AWS, "Using presigned URLs" https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html
4. AWS, "Retaining multiple versions of objects with S3 Versioning" https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html
5. Pricing: https://aws.amazon.com/ebs/pricing/ and https://aws.amazon.com/s3/pricing/

## Comparison and evidence
| Criterion | A. All on EBS | B. DB on EBS + files on S3 | Label |
|---|---|---|---|
| Access pattern | Block device, attached to one instance; good for database files | Object API over HTTPS; good for whole files | From sources 1, 2 |
| Sharing a file with a user | App would have to stream every file itself | App gives a short-lived presigned URL, the browser downloads from S3 | Source 3; **measured**: our URLs carry `X-Amz-Expires=300` (offline test `offline_s3_logic_test.txt`, and seen in the browser) |
| Version history | None (we would have to build it) | Built in: overwriting `reports/low-stock.csv` kept both versions | **Measured**: 2 versions listed in `aws_cli_operations.txt` |
| Recovery | EBS snapshot restores everything on the volume | Snapshot restores the DB; S3 objects are kept by S3 | **Measured**: snapshot restored and marker file + DB files found, `ebs_snapshot_restore.txt` |
| Survives losing the instance | Yes if the volume is kept | Photos survive even if the volume is deleted | Source 2 (design), not tested by us |
| Cost per GB-month | gp3 about $0.08 | gp3 $0.08 for the small DB volume, S3 Standard about $0.023 for photos | **Estimated** from the pricing pages (confirm in the Pricing Calculator) |
| Effort | Simple | Needs boto3 and a bucket, about 60 lines in `storage.py` | Opinion (our experience) |

## Choice and justification
**Option B.** The database needs a block device, so it goes on EBS (bind-mounted at `/data/postgres`). Photos and
reports are whole files that users download, and for those S3 gives presigned links and version history without extra code.
It also keeps the EBS volume small. Block Public Access stays on, so files are only reachable through our URLs.

## Container storage vs Docker volume vs EBS (R4)
| Type | What it is | Survives `docker rm`? | Survives losing the instance? |
|---|---|---|---|
| Container writable layer | Temporary layer inside the container | No | No |
| Docker named volume | Folder managed by Docker on the host's disk | Yes | Only if the host disk is kept (here: root EBS volume) |
| EBS data volume (our bind mount `/data`) | Separate network disk mounted on the host and bind-mounted into the container | Yes | Yes, it exists apart from the instance and can be snapshotted |

We proved the middle and last rows: items stayed at 7 after `docker compose down` + `up` and after an EC2 stop/start (`persistence_and_failure.txt`, `ec2_stop_start.txt`).

## Limitations / when we would choose differently
* If the app had many users and high traffic, we would use a managed database (RDS) instead of a container on EBS.
* With several app servers, local EBS uploads would not work at all; S3 would be mandatory (it already is in our design).
* A single EBS volume lives in one Availability Zone only, so this design is not multi-AZ.
