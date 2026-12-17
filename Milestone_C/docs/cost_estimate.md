# Cost estimate and cleanup (R8)

Region **us-east-1**, on-demand prices, USD. The Learner Lab hides the Billing and Cost Explorer pages, so the cost table was built with the
**AWS Pricing Calculator**, as the project file says. It is an **estimate**, not a measured bill.

* Saved estimate: https://calculator.aws/#/estimate?id=e466676870cdab4f59fbcfb2d8261b697da614e0
* Export of the same estimate: `evidence/aws_pricing_calculator_estimate.csv`
* Price pages for reference: EC2 https://aws.amazon.com/ec2/pricing/on-demand/, EBS https://aws.amazon.com/ebs/pricing/, S3 https://aws.amazon.com/s3/pricing/

## Assumptions (what we typed into the calculator)
* EC2: one t3.micro, Linux, On-Demand, **60 hours per month** (several lab sessions of up to 4 hours).
* EBS: one 8 GB gp3 root volume and one 8 GB gp3 data volume, both for **730 hours per month**, because a volume is billed for the whole month even when the instance is stopped.
* Snapshot: one monthly snapshot of the data volume (1 GB changed). The calculator charges the first snapshot as the full 8 GB; our real snapshot was 118 MiB, so this line is an over-estimate.
* S3 Standard: 1 GB, 1,000 PUT/POST/LIST requests, 5,000 GET requests.
* Public IPv4: the calculator has no hours field, so we entered 0.082 in-use addresses (60 of 730 hours).
* Data transfer out: about 1 GB per month, not entered because it is inside the free allowance (about $0).
* The calculator's 12-month figure ($31.80) does not apply: the project lasts about one month.

## Table (from the calculator)
| Item | Calculator input | Monthly cost |
|---|---|---|
| EC2 t3.micro | On-Demand, Linux, 60 hours per month | $0.62 |
| Root volume (EBS gp3) | 8 GB, 730 hours per month | $0.64 |
| Data volume (EBS gp3) | 8 GB, 730 hours, plus a monthly snapshot (1 GB changed) | $1.06 |
| S3 Standard | 1 GB, 1,000 PUT and 5,000 GET requests | $0.03 |
| Public IPv4 address | 0.082 in-use addresses (60 of 730 hours) | $0.30 |
| Data transfer out | about 1 GB, not entered | $0 |
| **Total** | | **$2.65 per month** |

## Possible hidden charges
| Risk | Why it costs | How we avoid it |
|---|---|---|
| Public IPv4 address | Billed per hour while the instance runs | Stop or terminate the instance when not working |
| EBS volumes of a **stopped** instance | EBS is billed while the volume exists, also when the instance is stopped | Delete volumes at the end |
| Snapshots | Billed per GB-month until deleted | `99_cleanup.sh` deletes all tagged snapshots |
| S3 object versions | Every overwrite of `reports/low-stock.csv` keeps a billed version | `99_cleanup.sh` empties all versions and delete markers before deleting the bucket |
| Elastic IP (idle) | Billed when not attached | We do not use one (needs instructor approval) |
| NAT Gateway | Hourly plus per-GB charge | Not used |
| Forgotten restored volumes | A restored volume bills until deleted | `06_snapshot_restore.sh` deletes it at the end (we saw `restored volume deleted`) |

## Cleanup checklist (run only when everything is collected)
- [ ] Download all of `evidence/` and take the final screenshots first.
- [ ] In CloudShell: `cd ~/Milestone_C/aws && bash 99_cleanup.sh`
- [ ] The script prints empty lines for "nothing left" (instances, volumes, snapshots) and an error saying the bucket no longer exists.
- [ ] Check in the console that these are empty or gone: EC2 > Instances, EC2 > Volumes, EC2 > Snapshots, S3 > buckets (our `inventory-mgr-...`), VPC > Your VPCs (`inventory-mgr-vpc`), Elastic IPs, Key pairs.
- [ ] Look at the credit shown in the Learner Lab dashboard and write the final value here. Value seen on 2026-12-14 after all tests: **Used $0 of $50** (`evidence/screenshots/R8_lab_credit.png`). Final value: `TODO`.
- [ ] Record the date and who ran the cleanup: `TODO`.

Status: the script was **tested in Milestone B for the network part**. The version with volumes, snapshots and the versioned bucket has **not been run yet**; it will be run at the end and the result written above.

