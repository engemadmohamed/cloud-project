# IAM permission matrix (R3)

The Learner Lab does not allow us to create IAM users, roles or policies. As the project file says, we
attached the pre-provisioned **LabInstanceProfile** (role **LabRole**) to the EC2 instance and built the
matrix on what that role can and cannot do. We tested each row. Evidence file in the last column.

## Who needs what

| Actor | Needs | How it gets access |
|---|---|---|
| Team member (lab user `voclabs`) | Create/inspect EC2, VPC, EBS, S3 from CloudShell | Learner Lab temporary credentials (expire with the session, never committed) |
| Deployed workload (Flask app on EC2) | Read/write objects in our one S3 bucket | Instance role LabRole, credentials come from the instance metadata, no keys in code or `.env` |
| Nobody (not needed) | Creating IAM users, changing IAM policies | Not allowed and not needed |

## Tested permissions

| # | Principal | Action | Resource | Expected | Actual | Evidence |
|---|---|---|---|---|---|---|
| 1 | EC2 instance (LabRole) | `sts:GetCallerIdentity` | - | Identity is the role | `assumed-role/LabRole/i-0d1d2fdb8f3022ebc` | `iam_tests.txt` |
| 2 | EC2 instance (LabRole) | `s3:ListBucket` | our bucket | Allowed | Allowed (`photos/`, `reports/` listed) | `iam_tests.txt` |
| 3 | EC2 instance (LabRole) | `s3:PutObject`, `s3:GetObject` | `tests/iam-test.txt` | Allowed | Allowed (uploaded and read back) | `iam_tests.txt` |
| 4 | EC2 instance (LabRole) | `iam:CreateUser` | any | **Denied** | `AccessDenied` ("no identity-based policy allows the iam:CreateUser action") | `iam_tests.txt` |
| 5 | Lab user (`voclabs`) | `iam:GetPolicy` on the LabRole policies | VocLabPolicy1-3 | We wanted to read the policy text | `AccessDenied` (explicit deny in `Pvoclabs1`) | `labrole_policy_denied.txt` |
| 6 | EC2 instance | Static access keys present? | server | None | `AWS_ACCESS_KEY_ID` count 0; `~/.aws` only has the CLI cache folder | `iam_tests.txt` |

Because the lab denies reading the policy documents (row 5), we could not copy the policy JSON. We only know
the policy names (three attached policies, `VocLabPolicy1`, `VocLabPolicy2`, `VocLabPolicy3`, and no inline
policies) and the behaviour above. This is the "equivalent documented test" the project file allows.

## Why a role and not access keys (R3)

* Role credentials are temporary and rotate automatically; an access key stays valid until someone deletes it.
* Nothing secret has to be stored on the server or in the repository, so there is nothing to leak in Git.
* The same app code works on any instance that has the role attached.
* Source: AWS, "IAM roles for Amazon EC2" https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html

## Least privilege: what we would do outside the lab

LabRole is broad (the lab gives it many services). In a normal account the app role would only get
`s3:GetObject` and `s3:PutObject` on `arn:aws:s3:::<our-bucket>/*` plus `s3:ListBucket` on the bucket. We could not
create and test such a policy in the lab, so this is a design statement, not a tested result.

## Application-level access control (separate from AWS IAM)

| App user | Can do | Cannot do (tested, `tests/vertical_slice.py`) |
|---|---|---|
| `staff1` (staff) | Add items, change quantity, view, export report | - |
| `manager1` (manager) | View, search, export report | Add items (HTTP 403) |
| Not logged in | Nothing | Redirected to the login page |
