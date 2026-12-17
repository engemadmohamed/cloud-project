from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "evidence", "screenshots")
COV = os.path.join(SHOTS, "for_submission_header_covered")
OUT = os.path.join(HERE, "Technical_Report.docx")

doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = Cm(2.0)
s.top_margin, s.bottom_margin = Cm(1.8), Cm(1.8)
st = doc.styles["Normal"]
st.font.name = "Arial"; st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(5)
st.paragraph_format.line_spacing = 1.12


def para(text="", bold=False, italic=False, size=None, color=None, align=None, after=None, before=None, keep=False):
    p = doc.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor.from_string(color)
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if before is not None: p.paragraph_format.space_before = Pt(before)
    if keep: p.paragraph_format.keep_with_next = True
    return p


def rich(parts, style=None, after=None):
    """parts: list of (text, bold) tuples"""
    p = doc.add_paragraph(style=style)
    for t, b in parts:
        r = p.add_run(t); r.bold = b
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p


def h1(t):
    return para(t, bold=True, size=14, color="1F3B63", before=12, after=4, keep=True)


def h2(t):
    return para(t, bold=True, size=11, before=8, after=3, keep=True)


def bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        r = p.add_run(bold_prefix); r.bold = True
    p.add_run(text if bold_prefix else text.lstrip())
    p.paragraph_format.space_after = Pt(2)
    return p


def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcol)
    tcPr.append(shd)


def table(rows, widths, size=8.5, header=True, bold_last=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"; t.autofit = False; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, txt in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(str(txt)); r.font.size = Pt(size)
            if (header and i == 0) or (bold_last and i == len(rows) - 1): r.bold = True
            if header and i == 0: shade(c, "E4E9F1")
            if i < len(rows) - 1: p.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(paths, caption, width_cm, total=17):
    n = len(paths)
    t = doc.add_table(rows=1, cols=n); t.autofit = False; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, pth in enumerate(paths):
        c = t.cell(0, j); c.width = Cm(total / n)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(pth, width=Cm(width_cm))
    para(caption, italic=True, size=8.5, color="444444", align=WD_ALIGN_PARAGRAPH.CENTER, after=6)


def pagebreak():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# footer page numbers
fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("Cloud Computing Project - Technical report - page "); r.font.size = Pt(8)
for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    run = fp.add_run(); run.font.size = Pt(8)
    if tag:
        el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), tag); run._r.append(el)
    else:
        el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = txt; run._r.append(el)

# ------------------------------------------------------------------ cover
para("Alamein International University", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, before=40, after=0)
para("Faculty of Computer Science & Engineering", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
para("Cloud Computing", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=40)
para("Technical Report", bold=True, size=24, color="1F3B63", align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
para("Design, Deploy, Secure & Operate a Containerized Application on AWS", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=26)
para("Inventory Manager for a Small Department Store Room", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
table([["#", "Team member", "ID", "Lead area"],
       ["1", "Mohamed Essam Mohamed", "21100810", "Solution architect / researcher"],
       ["2", "Youssef Mohammed Elbasosy", "23101518", "AWS compute and networking"],
       ["3", "Emadaldin Mohamed Emad Aref", "23101425", "Identity and storage"],
       ["4", "Mohamed Abdin Hegazy", "23101465", "Docker and deployment"],
       ["5", "Mohamed Mosad", "23101471", "Automation and cost"],
       ["6", "Youssef Hesham", "23101520", "Testing and documentation"]], [1, 6.2, 2.4, 6.2], size=9.5)
para("Team number: 16", align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Repository: https://github.com/MosadCreates/cloud_project", align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Submission: Milestone C, Week 14 (December 2026)", align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
pagebreak()

# ------------------------------------------------------------------ 1 Introduction
h1("1. Introduction")
h2("1.1 Problem and users")
para("Many small departments and student clubs keep their stock (cables, lab parts, stationery, spare devices) in an Excel sheet or "
     "just in somebody's head. The sheet gets out of date, two people edit different copies, and nobody knows how many items are left "
     "until they go and look. Our application, the Inventory Manager, stores every item once with its quantity, location and photo, "
     "and shows what is running low. There are two kinds of users: store room staff, who add items and change quantities, and department "
     "managers, who search the stock and download a low-stock report.")
h2("1.2 Scope and functional requirements")
bullet(" Log in as staff or manager (two roles, CSRF token on every form, server-side input validation).", "FR1")
bullet(" Staff add an item (name, category, quantity, minimum, location, optional photo) and change its quantity; removing more than the stock is refused.", "FR2")
bullet(" Everyone can search by name and filter by category, and open an item with its photo.", "FR3")
bullet(" A low-stock CSV report is exported; it is stored in S3 and handed to the user with a short-lived link.", "FR4")
para("The project is judged as a cloud solution, so we kept the application small (one Flask file, a few templates) and spent the effort on the "
     "infrastructure. All data is synthetic. The optional AI-agent/MCP extension is not part of this submission.", before=3)
h2("1.3 Where each requirement is covered")
table([["Requirement", "What we did", "Section"],
       ["R1 EC2", "One t3.micro, Amazon Linux 2023, us-east-1a, bootstrap script, app reachable on port 80", "3.1"],
       ["R2 VPC", "Custom VPC, public and private subnet, route tables, Internet Gateway, security group; 2 allowed and 3 blocked paths tested", "3.2, 5"],
       ["R3 IAM", "LabInstanceProfile role, permission matrix, one allowed and one denied action", "3.3"],
       ["R4 EBS", "Separate 8 GiB volume mounted at /data, database on it, survives recreation and stop/start, snapshot and restore", "3.4, 5"],
       ["R5 S3", "Private versioned bucket, presigned URLs, two report versions shown", "3.5"],
       ["R6 Docker", "Own Dockerfile, compose.yaml with two services, health checks, restart policy, measured image comparison", "3.6"],
       ["R7 AWS CLI", "Reusable script over EC2, EBS and S3, plus the scripts that built the environment", "3.7"],
       ["R8 Operations and cost", "Status, logs, two failure scenarios, cost table, cleanup checklist", "5, 6"]],
      [2.6, 12.2, 2.2])

# ------------------------------------------------------------------ 2 Architecture
h1("2. Architecture")
para("Figure 1 shows what we actually deployed. It follows the reference pattern of the project brief: one EC2 instance in a public subnet "
     "runs the Compose stack (application and database containers), the database files live on a separate EBS volume, and photos and "
     "reports live in a private S3 bucket.", after=3)
# Figure 1 gets its own landscape page so that the text in the diagram stays readable
land = doc.add_section(WD_SECTION.NEW_PAGE)
land.orientation = WD_ORIENT.LANDSCAPE; land.page_width, land.page_height = Cm(29.7), Cm(21)
figure([os.path.join(HERE, "architecture_diagram.png")], "Figure 1. Architecture of the deployed system with the six data flows. Resource IDs are the real ones from our Learner Lab account.", 25.4, total=25.6)
port = doc.add_section(WD_SECTION.NEW_PAGE)
port.orientation = WD_ORIENT.PORTRAIT; port.page_width, port.page_height = Cm(21), Cm(29.7)
h2("2.1 Data flows")
table([["#", "Flow", "How it works"],
       ["1", "Browser to app", "HTTP on port 80 through the Internet Gateway to the Flask container (container port 8000 mapped to host port 80)."],
       ["2", "App to database", "Over the Compose network only. The database container has no published port."],
       ["3", "Database to EBS", "PostgreSQL data directory is bind-mounted from /data/postgres on the EBS volume."],
       ["4", "App to S3", "boto3 uploads photos and the report with the credentials of the instance role."],
       ["5", "S3 to browser", "The app gives the browser a presigned URL (valid 300 seconds); the browser downloads straight from S3."],
       ["6", "Admin to EC2", "SSH on port 22, allowed only from two single IP addresses."]], [0.8, 3.4, 12.8])
h2("2.2 AWS services used")
table([["Service", "Resource", "Purpose"],
       ["EC2", "t3.micro, Amazon Linux 2023, us-east-1a", "Runs Docker and the Compose stack"],
       ["VPC", "10.0.0.0/16, public 10.0.1.0/24, private 10.0.2.0/24, Internet Gateway, 2 route tables, 1 security group", "Network boundary"],
       ["IAM", "LabInstanceProfile (LabRole)", "Role credentials for S3 access, no access keys"],
       ["EBS", "8 GiB gp3 data volume, snapshots", "Persistent block storage for PostgreSQL, backup and recovery"],
       ["S3", "One bucket, versioning on, Block Public Access on", "Item photos and the exported report"],
       ["AWS CLI / CloudShell", "Bash scripts in the repository", "Creating, checking, testing and removing the environment"]], [2.6, 8.2, 6.2])
h2("2.3 Network and security rationale")
para("The VPC uses 10.0.0.0/16. The public subnet (10.0.1.0/24) has a route to the Internet Gateway; the private subnet (10.0.2.0/24) has only "
     "the local route. We did not create a NAT Gateway (it is not required and costs money), so an instance in the private subnet could not "
     "download images or packages. For that reason the private subnet is created and documented as the place for internal-tier resources, but "
     "the Compose stack runs in the public subnet, as the brief describes. The database is protected twice: it has no published port and the security group has no rule for 5432.")
table([["Direction", "Port", "Source", "Why"],
       ["Inbound", "80 / TCP", "0.0.0.0/0", "Users reach the web application"],
       ["Inbound", "22 / TCP", "two single /32 addresses (a team PC and the CloudShell session)", "Administration only from known places"],
       ["Inbound", "5432", "none", "Database must not be reachable from outside"],
       ["Outbound", "all", "default", "Pulling images and packages, calling S3"]], [2.2, 2.2, 6.6, 6.0])
para("A weakness we accept: the application is served over plain HTTP, and the single instance in one Availability Zone is a single point of failure "
     "(Section 6.4).", after=3)

# ------------------------------------------------------------------ 3 Implementation
h1("3. Implementation")
h2("3.1 EC2 (R1)")
para("We launched one Linux instance: AMI Amazon Linux 2023 (ami-077b05da33b42e8ba, the latest x86_64 image when we launched; the script looks it up automatically), type t3.micro, "
     "Region us-east-1, Availability Zone us-east-1a, an 8 GiB gp3 root volume and the LabInstanceProfile role. t3.micro was chosen because it is the cheapest type "
     "that runs two small containers (the app used about 45 MiB and the database about 20 MiB of the 913 MiB of RAM, measured with docker stats) and it is "
     "allowed in the lab. Amazon Linux 2023 was chosen because it is maintained by AWS and has the AWS CLI installed.", after=3)
para("The server bootstrap (script 04_bootstrap_ec2.sh) installs Docker and git with dnf, enables the Docker service, installs the Compose plugin, "
     "finds the extra disk, formats it as XFS only if it has no file system, mounts it at /data using its UUID in /etc/fstab (with nofail), and creates "
     "/data/postgres and /data/uploads. It can be run again safely. The deployment script (05_deploy_app.sh) copies the project to the server, creates a .env file "
     "there with random secrets (it is never in Git) and runs docker compose up. The application endpoint is http://<public IP>; the IP changes after every stop and start "
     "(54.158.27.180 became 54.166.156.22 in our test), so we record the new address each time.")
h2("3.2 VPC and network isolation (R2)")
para("The network was created with AWS CLI commands (01_network_and_ec2.sh): VPC, two subnets, Internet Gateway, one route table per subnet and the security group of Section 2.3. "
     "Figure 2 shows the two route tables in the console. The public one has 0.0.0.0/0 pointing to the Internet Gateway; the private one has only the local route.", after=3)
figure([os.path.join(COV, "R2_public_route_table.png"), os.path.join(COV, "R2_private_route_table.png")],
       "Figure 2. Public route table (left, route to the Internet Gateway) and private route table (right, local route only).", 8.4)
para("We tested the boundaries with script 09_network_tests.sh. Allowed paths: (1) curl to http://<IP>/health returned HTTP 200; (2) the app container connected to db:5432 over the Compose network. "
     "Blocked paths: (3) a connection to <IP>:5432 from outside timed out; (4) SSH from an address that is not in the security group timed out (we removed the rule for our CloudShell for a few seconds "
     "and put it back); (5) nothing listens on port 5432 on the host. Output: evidence/network_tests.txt.")
h2("3.3 IAM and access control (R3)")
para("The Learner Lab does not allow creating IAM users, roles or policies, so we attached the pre-provisioned LabInstanceProfile (role LabRole) to the instance and built the permission matrix on what we observed. "
     "From the instance, listing the bucket and writing and reading an object were allowed, while iam:CreateUser returned AccessDenied. The server has no access keys: the identity is the assumed role and "
     "no AWS_ACCESS_KEY_ID exists. Reading the role's policy text was also denied by the lab (explicit deny), which we recorded as evidence.", after=3)
table([["Principal", "Action", "Result", "Evidence"],
       ["Instance role (LabRole)", "s3:ListBucket on our bucket", "Allowed", "iam_tests.txt"],
       ["Instance role (LabRole)", "s3:PutObject / s3:GetObject", "Allowed", "iam_tests.txt"],
       ["Instance role (LabRole)", "iam:CreateUser", "AccessDenied", "iam_tests.txt"],
       ["Lab user", "iam:GetPolicy on the role policies", "AccessDenied (explicit deny)", "labrole_policy_denied.txt"]], [4.0, 5.0, 4.2, 3.8])
para("Roles are preferred to embedded access keys because role credentials are temporary and rotate automatically, nothing secret has to be stored on the server or committed to Git, and the same code works "
     "on any instance that has the role (AWS documentation, Section 7). Outside the lab we would give the role only the three S3 actions on our bucket; we could not create and test such a policy here, so this is a design statement and not a result.")
h2("3.4 EBS persistent storage and recovery (R4)")
para("script 03_ebs_s3_setup.sh creates an 8 GiB gp3 volume in the same Availability Zone and attaches it as /dev/sdf (it appears as /dev/nvme1n1). The bootstrap script formats it and mounts it at /data. "
     "The database container's data directory is bind-mounted from /data/postgres, so the database files are on EBS. We set DB_DATA_PATH=/data/postgres in the server's .env; locally the same compose file uses a named Docker volume.", after=3)
para("Container storage, Docker volumes and EBS differ in how long they live: the container's writable layer disappears with the container; a named Docker volume survives container removal but lives on the host's disk; "
     "an EBS volume exists on its own, survives the instance, and can be snapshotted. We verified persistence two ways: the item count stayed at 7 after docker compose down and up, and again after an EC2 stop and start (Section 5).", after=3)
para("Snapshot and restore (script 06): we wrote a marker file to /data, created a snapshot (118 MiB, completed), created a new volume from it, attached it, mounted it read-only and found the marker file and the PostgreSQL files on it "
     "(PG_VERSION, base, global). The restored volume was then deleted. Our first attempt failed because the script mounted the wrong disk; we fixed it and resumed with the same snapshot. Both attempts are in the evidence file.")
h2("3.5 S3 object storage (R5)")
para("The bucket has versioning enabled and all four Block Public Access settings on. It holds the item photos (photos/<random name>) and the low-stock report (reports/low-stock.csv). The application never exposes the bucket: "
     "it creates a presigned URL valid for 300 seconds. Because the report is written to the same key every time, each export creates a new version: the console showed two versions with different version IDs (Figure 3, right). "
     "The photo opened from a presigned URL (https://<bucket>.s3.amazonaws.com/photos/...?X-Amz-...) is shown in Figure 3 (left).", after=3)
figure([os.path.join(SHOTS, "T1_app_on_ec2_item_page.png"), os.path.join(COV, "R5_s3_versions.png")],
       "Figure 3. Application on EC2 showing an item with its photo (left); two versions of reports/low-stock.csv in S3 (right).", 8.4)
para("Why S3 for these files: they are whole files that users download, need links with an expiry and benefit from version history. Why EBS for the database: PostgreSQL needs a normal file system with fast random writes (decision 1, Section 4).")
h2("3.6 Docker (R6)")
para("The application image is built from our own Dockerfile (python:3.12-slim, multi-stage, non-root user uid 1000, a HEALTHCHECK that calls /health, gunicorn with two workers and access logging) and a .dockerignore. "
     "compose.yaml runs two services: app (Flask) and db (postgres:16-alpine). The database has a pg_isready health check and no published port; the app waits for the database with depends_on: condition: service_healthy; both have restart: unless-stopped; "
     "configuration comes from environment variables (.env.example is committed, .env is not); data goes to bind mounts on EBS.", after=3)
para("Two image/runtime improvements with one measurement: (1) a slim base image and (2) a multi-stage build with a non-root user and dependency caching. We built the same app three ways on one PC and measured (evidence/docker_image_comparison.txt):", after=3)
table([["Variant", "Size (MiB)", "Cold build (s)", "Rebuild after code change (s)", "Runs as"],
       ["A: python:3.12, single stage", "1630", "184.3", "1.8", "root"],
       ["B: python:3.12-slim, single stage", "254", "55.7", "2.1", "root"],
       ["C (final): slim, multi-stage", "258", "33.1", "1.5", "appuser"]], [5.8, 2.2, 2.6, 4.0, 2.4])
para("The slim base image made the image 84% smaller. The multi-stage build did not reduce size here (+4 MiB) because our packages install as ready-made wheels; its value is the non-root runtime user. "
     "Cold build times include downloads and vary between runs, so we only treat them as indicative.")
h2("3.7 AWS CLI and repeatable operations (R7)")
para("All infrastructure was created and checked with the AWS CLI from CloudShell using numbered scripts in the aws/ folder (01 network and EC2, 03 EBS and S3, 05 deploy, 06 snapshot, 07 status report, 08 IAM tests, 09 network tests, 10-12 failure and persistence tests, 99 cleanup). "
     "The reusable script is 07_cli_operations.sh: it takes INSTANCE, VOLUME, BUCKET and REGION from state.env or the environment, uses no embedded credentials, runs only read-only commands (describe-instances, describe-instance-status, describe-volumes, describe-snapshots, "
     "get-bucket-versioning, get-public-access-block, s3 ls, list-object-versions) across EC2/EBS and S3, reports a failing command without stopping, and exits non-zero if any failed. Our run reported \"failed commands: 0\".", after=3)
para("Advantage over the Management Console: a script can be run again and gives the same, saved, text output, which is what we used as evidence and for the quick rebuild after each lab session. Limitation: the CLI gives no overview of how resources relate (the console route-table and subnet views were clearer), "
     "and the error messages are long and need some experience to read.")
h2("3.8 Reproducibility")
para("Everything needed to rebuild the environment is in the repository: the code, Dockerfile, compose.yaml, .dockerignore, .env.example, the scripts and a README with local start, AWS deployment, tests, troubleshooting and teardown. "
     "Lab sessions end after four hours and stop the instance, so we never rely on state kept only on the server: after a session we start the instance and run 05_deploy_app.sh again.")

# ------------------------------------------------------------------ 4 Research
h1("4. Research and trade-offs")
para("We investigated three decisions. The full records (one page each) are in docs/decisions/; here is the short version. Evidence is labelled measured (we ran it), estimated (from a price list or document) or opinion.", after=3)
h2("Decision 1: where should each kind of data be stored?")
table([["Item", "Content"],
       ["Alternatives", "A: everything on the EBS volume. B: database on EBS, photos and reports on S3."],
       ["Criteria", "Access pattern, sharing with users, versioning, recovery, cost, effort."],
       ["Sources", "AWS: What is Amazon EBS; What is Amazon S3; S3 presigned URLs; S3 Versioning; EBS and S3 pricing pages."],
       ["Evidence", "Measured: 2 object versions kept; presigned URL with 300 s expiry; snapshot restored with marker and database files. Estimated: gp3 about $0.08/GB-month, S3 Standard about $0.023/GB-month. Opinion: option B needs about 60 more lines of code."],
       ["Choice", "B. The database needs a block device; photos and reports are whole files that benefit from presigned links and versions."],
       ["Limitations", "With real traffic we would use a managed database (RDS); one EBS volume is limited to one Availability Zone."]], [2.6, 14.4])
h2("Decision 2: public or private placement of the containers (no NAT Gateway)")
table([["Item", "Content"],
       ["Alternatives", "A: both containers in the public subnet, database port closed. B: app in the public subnet, database on a second EC2 in the private subnet. C: everything private behind a NAT Gateway."],
       ["Criteria", "Attack surface, ability to pull images, cost, effort."],
       ["Sources", "AWS: Subnets for your VPC; NAT gateways; Security groups; the project brief (R2)."],
       ["Evidence", "Measured for A: 5432 unreachable from outside, nothing listening on the host, app reaches db over the Compose network. Estimated: a NAT Gateway costs roughly $30 or more per month if left running. Opinion: B needs a pre-built image because the private host has no internet."],
       ["Choice", "A. It meets the isolation requirement in two layers and fits the lab credit. The private subnet exists with no route to the Internet Gateway, so it adds a place for internal resources later, but it cannot host the stack without NAT."],
       ["Limitations", "In production we would put the database on its own host or RDS in the private subnet, and add HTTPS."]], [2.6, 14.4])
h2("Decision 3: base image and build design")
table([["Item", "Content"],
       ["Alternatives", "A: full python image. B: slim, single stage. C: slim, multi-stage, non-root."],
       ["Criteria", "Image size, build time, security, maintainability."],
       ["Sources", "Docker: Building best practices; Multi-stage builds."],
       ["Evidence", "Measured (table in Section 3.6): 1630 / 254 / 258 MiB; only C runs as non-root. Cold build times are noisy (one run each)."],
       ["Choice", "C: the slim base gives the big saving and C adds a non-root user and a health check for 4 MiB."],
       ["Limitations", "Measured once on a laptop, not on the instance; multi-stage would save more space with packages that need compilers."]], [2.6, 14.4])

# ------------------------------------------------------------------ 5 Verification
h1("5. Verification and recovery")
para("All tests were run on 2026-12-14 in the Learner Lab. Each has a goal, steps, expected and actual result in docs/test_report.md, with an output file in evidence/.", after=3)
table([["Test", "What we checked", "Result", "Evidence"],
       ["T1 Reachability", "Add an item with a photo, view it, export the report on the EC2 endpoint; manager has no Add item", "Pass", "screenshots, network_tests"],
       ["T2 Containers", "Both services healthy, app connects to db:5432, logs visible", "Pass", "network_tests, persistence_and_failure"],
       ["T3 Persistence", "7 items before and after container recreation and after EC2 stop/start; /data remounted", "Pass", "persistence_and_failure, ec2_stop_start"],
       ["T4 S3 protection", "Two report versions, versioning enabled, Block Public Access on, 300 s presigned URL", "Pass", "aws_cli_operations, screenshots"],
       ["T5 Recovery", "Snapshot restored to a new volume, marker and database files found", "Pass", "ebs_snapshot_restore"],
       ["T6 Security", "2 allowed and 3 blocked network paths; IAM allowed and denied actions", "Pass", "network_tests, iam_tests"],
       ["T7 Automation", "07_cli_operations.sh ran with 0 failed commands", "Pass", "aws_cli_operations"],
       ["T8 Operational failure", "Stopped container diagnosed and recovered; killed process restarted automatically (RestartCount 0 to 1)", "Pass", "persistence_and_failure, crash_restart"]],
      [3.0, 8.6, 1.4, 4.0])
h2("5.1 Incident and recovery")
para("We staged two failures. First, we stopped the application container: the health check from the server failed with HTTP 000, docker ps -a showed the container as Exited and the last log lines showed a clean shutdown; docker compose up -d "
     "brought it back to healthy in about twenty seconds and the database was untouched. Second, we simulated a crash by killing the application's main process with kill -9 from the host: the container stopped, Docker restarted it by itself "
     "because of restart: unless-stopped, it was healthy again within seconds and RestartCount went from 0 to 1. A kill sent through Docker does not give this result: in our first attempt, docker kill left the container down and RestartCount stayed 0. "
     "The Docker documentation says the restart policy is ignored when a container is stopped manually (Section 7); the same happened for docker kill in our test, so we used a host-level kill to imitate a real crash. "
     "Recovery of data was shown by the snapshot restore (Section 3.4).")
h2("5.2 Problems we found while testing")
bullet(" the re-uploaded zip did not replace the old one in CloudShell, so the first redeploy used old code (Docker reported every layer as cached). We now delete the old zip first and check its file list.", "Old code deployed:")
bullet(" our script took the data disk for the restored disk because /data is a whole disk without partitions. Fixed, and the script now always deletes the restored volume.", "Wrong disk in the snapshot test:")
bullet(" docker compose exec read the rest of the script from SSH's input. Fixed with </dev/null.", "Test script stopped early:")
bullet(" our first crash test used docker kill, and the container was not restarted (RestartCount stayed 0); replaced by a host-level kill -9.", "Restart test failed:")
h2("5.3 Limitations of our verification")
bullet(" Offline tests with a fake S3 only check our code logic; the real S3 results come from the lab.")
bullet(" The LabRole policy text could not be read, so the permission matrix is based on observed behaviour.")
bullet(" Image build times were measured once on a laptop. Prices are estimates from the AWS Pricing Calculator, not measured bills.")

# ------------------------------------------------------------------ 6 Cost etc
h1("6. Cost, reflection and conclusion")
h2("6.1 Cost estimate")
para("Region us-east-1, on-demand prices. The lab hides the billing pages, so we built the estimate in the AWS Pricing Calculator: "
     "https://calculator.aws/#/estimate?id=e466676870cdab4f59fbcfb2d8261b697da614e0 (the export is in evidence/aws_pricing_calculator_estimate.csv). "
     "It assumes about 60 hours of EC2 and a full month for the EBS volumes. It is an estimate, not a measured bill. "
     "The Learner Lab showed Used $0 of $50 on 2026-12-14 after all tests.", after=3, keep=True)
table([["Item", "Calculator input", "Monthly cost"],
       ["EC2 t3.micro", "On-Demand, Linux, 60 hours per month", "$0.62"],
       ["Root volume (EBS gp3)", "8 GB, 730 hours per month", "$0.64"],
       ["Data volume (EBS gp3)", "8 GB, 730 hours, plus a monthly snapshot (1 GB changed)", "$1.06"],
       ["S3 Standard", "1 GB, 1,000 PUT and 5,000 GET requests", "$0.03"],
       ["Public IPv4 address", "0.082 in-use addresses (60 of 730 hours)", "$0.30"],
       ["Data transfer out", "about 1 GB, not entered (inside the free allowance)", "$0"],
       ["Total", "", "$2.65 per month"]], [4.2, 9.0, 3.8], bold_last=True)
para("The calculator charges the first snapshot as a full 8 GB ($0.40); ours was 118 MiB, so that line is an over-estimate. EBS is billed for the whole month even while the instance is stopped. "
     "The 12-month figure ($31.80) does not apply: the project lasts about one month.", after=3)
para("Possible hidden charges: the public IPv4 address while the instance runs; EBS volumes of a stopped instance; snapshots; every S3 object version; an idle Elastic IP; a NAT Gateway; a forgotten restored volume "
     "(our script deletes it). We used no Elastic IP and no NAT Gateway.", after=3)
h2("6.2 Cleanup")
para("The script 99_cleanup.sh terminates the instance, deletes all volumes and snapshots tagged Project=inventory-mgr, empties the bucket including every version and delete marker, deletes the bucket and removes the network and key pair. "
     "It prints what is left, and we then check the console. The network and instance part of the script was tested on 2026-12-14 (the Milestone B run: the instance was terminated, then the key pair, security group, route tables, Internet Gateway, subnets and VPC were deleted, with no errors reported). "
     "The version that also removes the EBS volumes, snapshots and the versioned bucket runs after the discussion, because it deletes the environment we demonstrate; its date and result will be recorded in docs/cost_estimate.md.")
h2("6.3 What we learned")
bullet(" A scripted deployment made the four-hour session limit harmless: after a restart (new IP) the stack came back by itself (volume mounted from /etc/fstab, restart policy).")
bullet(" Real tests found five bugs that code reading did not (Section 5.2). A feature only counted when we had run it and kept the output.")
bullet(" Docker details matter in operations: restart policies ignore manual stops, and the health check is what makes depends_on and monitoring meaningful.")
bullet(" The private subnet without NAT is easy to build and easy to misunderstand: it isolates resources, but it also isolates them from installing anything.")
h2("6.4 Future improvements")
para("HTTPS with a reverse proxy; the database on its own instance or RDS; a load balancer and a second Availability Zone; scheduled snapshots; CloudWatch alarms; infrastructure as code; "
     "a least-privilege role (the lab does not allow it); and a secret store. The optional AI-agent/MCP extension was not implemented.")
h2("6.5 Conclusion")
para("We delivered a working, reproducible application on EC2 with a custom VPC, an isolated database, persistent EBS storage with a tested snapshot restore, a private versioned S3 bucket with presigned access, a role instead of keys, "
     "two cooperating containers with health checks, and a set of scripts and tests with saved evidence for each requirement. The design is simple on purpose and we know its limits: one instance, one Availability Zone and plain HTTP.")

pagebreak()
# ------------------------------------------------------------------ 7 references + appendices
h1("7. References")
for ref in [
    "AWS, IAM roles for Amazon EC2. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html",
    "AWS, Restoring an Amazon EBS volume from a snapshot. https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html",
    "AWS, What is Amazon EBS? https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html",
    "AWS, What is Amazon S3? https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html",
    "AWS, Sharing objects with presigned URLs. https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html",
    "AWS, Retaining multiple versions of objects with S3 Versioning. https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html",
    "AWS, Subnets for your VPC. https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html",
    "AWS, NAT gateways. https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html",
    "AWS, Security groups. https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html",
    "AWS pricing pages: EC2 https://aws.amazon.com/ec2/pricing/on-demand/ ; EBS https://aws.amazon.com/ebs/pricing/ ; S3 https://aws.amazon.com/s3/pricing/ ; Pricing Calculator https://calculator.aws/",
    "Docker, Building best practices. https://docs.docker.com/build/building/best-practices/",
    "Docker, Multi-stage builds. https://docs.docker.com/build/building/multi-stage/",
    "Docker, Start containers automatically (restart policies). https://docs.docker.com/engine/containers/start-containers-automatically/",
    "The project description and the Learner Lab guides supplied by the course."]:
    p = para(ref, size=9, after=2)
    p.paragraph_format.left_indent = Cm(0.5)
para("All links were opened on 2026-12-14. The cost figures in Section 6 come from the AWS Pricing Calculator (link in Section 6.1) and are estimates.", italic=True, size=8.5, before=4)

h1("Appendix A. Individual contribution table")
para("Each member must record their own work here (member, task, date, commit or evidence), as required by the project file. The same table is kept in docs/contribution_log.md and in the Git history.", after=3)
table([["Member", "Lead area", "Tasks done (fill in)", "Date", "Commit / evidence"],
       ["Mohamed Essam Mohamed", "Solution architect / researcher", "TODO", "TODO", "TODO"],
       ["Youssef Mohammed Elbasosy", "AWS compute and networking", "TODO", "TODO", "TODO"],
       ["Emadaldin Mohamed Emad Aref", "Identity and storage", "TODO", "TODO", "TODO"],
       ["Mohamed Abdin Hegazy", "Docker and deployment", "TODO", "TODO", "TODO"],
       ["Mohamed Mosad", "Automation and cost", "TODO", "TODO", "TODO"],
       ["Youssef Hesham", "Testing and documentation", "TODO", "TODO", "TODO"]], [4.0, 3.8, 4.4, 1.8, 3.0])

h1("Appendix B. Key commands")
table([["Purpose", "Command"],
       ["Run locally", "docker compose up -d --build ; python tests/vertical_slice.py"],
       ["Create network and EC2", "bash aws/01_network_and_ec2.sh"],
       ["Create EBS volume and S3 bucket", "bash aws/03_ebs_s3_setup.sh"],
       ["Deploy to EC2", "bash aws/05_deploy_app.sh"],
       ["Status report (R7)", "bash aws/07_cli_operations.sh"],
       ["IAM and network tests", "bash aws/08_iam_tests.sh ; bash aws/09_network_tests.sh"],
       ["Snapshot and restore", "bash aws/06_snapshot_restore.sh"],
       ["Persistence, failure, crash, stop/start", "bash aws/10_persistence_and_failure.sh ; 11_crash_restart.sh ; 12_stop_start_test.sh"],
       ["Remove everything", "bash aws/99_cleanup.sh"]], [5.2, 11.8], size=8.5)

h1("Appendix C. AI-assistance declaration")
para("We used Claude (Anthropic) as an assistant in this project, as allowed by the rules if declared. It helped to draft the proposal, the first version of the application code, the Docker files, the AWS shell scripts and the documents, and it explained errors that we pasted from our own lab runs. "
     "We chose the topic, ran every script in our own Learner Lab, collected all the evidence, and checked each result in this report against the output files. The detailed table (who ran and can explain which part) is in docs/ai_assistance_declaration.md. "
     "[Each member adds one sentence about the parts they personally ran and can explain.]", after=3)

h1("Appendix D. Evidence index")
table([["File (evidence/)", "What it shows"],
       ["local_vertical_slice_test.txt", "13/13 local checks of the application"],
       ["offline_s3_logic_test.txt", "6/6 offline checks of the S3 code (fake S3)"],
       ["aws_vpc_ec2.txt", "VPC, subnets, route tables (private one has only the local route), security group, instance"],
       ["aws_cli_operations.txt", "Reusable script output (T7), S3 versions, Block Public Access"],
       ["iam_tests.txt, labrole_policy_denied.txt", "IAM allowed and denied actions"],
       ["network_tests.txt", "Allowed and blocked paths"],
       ["ebs_snapshot_restore.txt", "Snapshot and restore (T5)"],
       ["persistence_and_failure.txt, crash_restart.txt, ec2_stop_start.txt", "T3 and T8"],
       ["docker_image_comparison.txt", "Image size and build time comparison"],
       ["screenshots/", "Console and application screenshots (headers covered in for_submission_header_covered/)"]], [7.0, 10.0], size=8.5)

doc.core_properties.title = "Technical Report - Inventory Manager on AWS"
doc.save(OUT)
print("saved", OUT)
