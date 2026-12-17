# Decision 2: Where should the application and the database run in the VPC?

**Decision question:** Should the containers run in the public subnet, or should some be in the private subnet, given that we have no NAT Gateway?

## Alternatives
| Option | Description |
|---|---|
| A. Both containers on one EC2 in the public subnet | The database port is not published and has no security-group rule. The private subnet exists but is empty (reserved). |
| B. App EC2 in public subnet, database on a second EC2 in the private subnet | Database host has no public IP; only the app security group can reach it. |
| C. Everything in the private subnet behind a NAT Gateway | Instance has no public IP, outbound internet through NAT. |

## Criteria
Attack surface, ability to pull images/packages, setup effort, cost, fit for the lab limits.

## Sources
1. AWS, "Subnets for your VPC" https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html
2. AWS, "NAT gateways" https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html
3. AWS, "Security groups" https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html
4. Project brief, sections R2 and "Optional extension (bonus)".

## Comparison and evidence
| Criterion | A | B | C | Label |
|---|---|---|---|---|
| A subnet is "public" only if its route table has a route to an Internet Gateway | - | - | - | Source 1 |
| Can the instance pull Docker images and packages | Yes (route to IGW) | App yes; DB host no, needs a pre-built AMI or images delivered via S3 | Yes, through NAT | Source 2, brief |
| Is the database reachable from the internet | No: no SG rule and port not published | No: no public IP | No | **Measured** for A: `network_tests.txt` (port 5432 blocked, nothing listening on the host) |
| Extra cost | None | A second instance, about double the EC2 hours | NAT Gateway is billed per hour plus per GB, roughly $30+ per month if left on | **Estimated**, not measured (the brief says NAT is not required and not to be used without approval) |
| Setup effort | Low | High (no internet on the DB host) | Medium | Opinion |
| Fits a Learner Lab with limited credit | Yes | Partly | No | Opinion |

## Choice and justification
**Option A.** It satisfies the isolation requirement in two layers: the database container has no `ports:` entry in
`compose.yaml` (reachable only over the Compose network) and the security group has no rule for 5432. We verified both
(`network_tests.txt`: allowed path app to `db:5432`; blocked paths: 5432 from the internet, SSH from an unauthorised IP,
5432 not published on the host). The private subnet (10.0.2.0/24) is created with a route table that has **no** route to the
Internet Gateway (only the local 10.0.0.0/16 route), so it adds a place for internal-tier resources later without any internet path.
What the private subnet adds without NAT: nothing is reachable from the internet in it, but it also cannot install anything. For
that reason it is only a documented placement here.

Evidence: `evidence/aws_vpc_ec2.txt` (collected with `bash aws/02_describe_evidence.sh` on this deployment, 2026-12-14) shows
that the private route table `inventory-mgr-private-rt` has only the local 10.0.0.0/16 route, while `inventory-mgr-public-rt` also has
0.0.0.0/0. The console screenshots `R2_private_route_table.png` and `R2_public_route_table.png` show the same.

## Limitations / when we would choose differently
* In production we would use option B or C: the database on its own instance (or RDS) in a private subnet, so that a bug in the
  app host cannot expose it.
* The app host is public (port 80, plain HTTP). In production we would add HTTPS and a load balancer.
* Our single instance is a single point of failure (see the stop/start test: the IP changes and the site is down while it restarts).
