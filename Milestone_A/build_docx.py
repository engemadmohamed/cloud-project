from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r"C:\Users\moham\Desktop\cloud_project\Milestone_A\Milestone_A_Proposal.docx"
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(1.8)
sec.top_margin, sec.bottom_margin = Cm(1.5), Cm(1.4)

st = doc.styles["Normal"]
st.font.name = "Arial"; st.font.size = Pt(9.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.1

def para(text="", bold_prefix=None, size=None, bold=False, italic=False, color=None, after=None, before=None, style=None):
    p = doc.add_paragraph(style=style)
    if bold_prefix:
        r = p.add_run(bold_prefix); r.bold = True
        if size: r.font.size = Pt(size)
    r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor.from_string(color)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if before is not None: p.paragraph_format.space_before = Pt(before)
    return p

def h2(text):
    p = para(text, size=11.5, bold=True, before=7, after=3)
    p.paragraph_format.keep_with_next = True
    return p

def bullet(bold, text):
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(bold); r.bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(2)
    return p

def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcol)
    tcPr.append(shd)

def table(rows, widths, bold_last=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.autofit = False
    for i, row in enumerate(rows):
        for j, txt in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j])
            c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
            r = p.add_run(txt); r.font.size = Pt(8.5)
            if i == 0 or (bold_last and i == len(rows) - 1): r.bold = True
            if i == 0: shade(c, "E9E9E9")
            if i < len(rows) - 1: p.paragraph_format.keep_with_next = True
    return t

para("Cloud Computing Project - Milestone A: Proposal", size=9.5, color="444444", after=2)
para("Inventory Manager for a Small Department Store Room on AWS", size=15, bold=True, after=2)
para("Team number: 16  |  Submitted: Week 11", size=9.5, color="444444", after=4)

h2("1. Problem statement")
para("Many small departments and student clubs still keep their stock (cables, lab parts, stationery, spare devices) in an "
     "Excel sheet or just in somebody's head. The sheet gets out of date, two people edit different copies, and nobody knows "
     "how many items are left until they go to the store room and look. Items also get lost because there is no photo or "
     "record of where they are kept. We want a small web application where every item is stored once with its quantity, "
     "location and photo, and where it is easy to see what is running low. We chose this topic because it needs a database "
     "that must not lose data, and it needs file storage for photos and reports, which fits EBS and S3 naturally.")

h2("2. Intended users")
bullet("Store room staff", " who add items, update quantities and check stock (main users).")
bullet("Department managers", " who search the stock and download the low-stock report.")
para("All data in the project will be synthetic test data only.", before=2)

h2("3. Two key user workflows")
para("A staff member opens the site, fills a form (name, category, quantity, location) and uploads a photo. The Flask app saves "
     "the record in PostgreSQL and uploads the photo to S3. Later they can change the quantity when stock is used or refilled.",
     bold_prefix="Workflow 1 - Add or update an item. ")
para("A manager searches or filters by name/category, opens an item and sees its photo (through a short-lived presigned URL), then "
     "clicks a button to export a low-stock CSV report. The report is saved in S3 and downloaded with a presigned URL. All records "
     "are still there after a container restart.", bold_prefix="Workflow 2 - Search stock and get a report. ")

h2("4. Initial architecture")
para("We follow the reference pattern in the project brief: one EC2 instance in the public subnet runs both containers with Docker "
     "Compose. The database port is never published to the host and the security group has no rule for 5432, so PostgreSQL can only "
     "be reached from the app container. Database files live on a separate EBS volume mounted at /data. Item photos and exported "
     "reports go to S3 (versioning on, Block Public Access on) and the app uses the instance profile, so no access keys are stored anywhere.")
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(r"C:\Users\moham\Desktop\cloud_project\Milestone_A\diagram.png", width=Cm(17.2))
p.paragraph_format.space_after = Pt(2)
para("Figure 1. Planned architecture (this is the plan, nothing is deployed yet). The private subnet is created and documented but "
     "does not host the Compose stack because there is no NAT Gateway.", size=8.2, italic=True, color="444444")

h2("5. Preliminary AWS cost estimate")
para("Region us-east-1, on-demand prices as we currently understand them. We assume about 60 hours of EC2 runtime over the project "
     "(several 4-hour lab sessions). These are estimates and we will recheck them with the AWS Pricing Calculator.").paragraph_format.keep_with_next = True
table([["Item", "Assumption", "Estimated cost"],
       ["EC2 t3.micro", "60 h x about $0.0104/h", "$0.62"],
       ["Root EBS (gp3)", "8 GB, 1 month", "$0.64"],
       ["Data EBS (gp3)", "8 GB, 1 month", "$0.64"],
       ["EBS snapshots", "about 2 GB used, 2 snapshots", "$0.20"],
       ["S3 storage + requests", "under 1 GB of photos and reports", "under $0.05"],
       ["Public IPv4 address", "60 h x about $0.005/h", "$0.30"],
       ["Data transfer out", "small demo traffic", "about $0"],
       ["Total", "", "about $2.5"]], [4.2, 8.6, 4.2], bold_last=True)
para("We will not use Elastic IPs, NAT Gateways or any other paid service without asking the instructor first, and we will stop or "
     "delete everything using a cleanup checklist at the end.", before=4)

h2("6. Main risks")
table([["Risk", "What we plan to do"],
       ["Lab sessions end after 4 hours", "EC2 stops and the public IP changes. Keep everything in Git, script the deployment, note the new IP each time."],
       ["IAM creation is blocked", "We cannot make our own roles. We will use LabRole, document its policy and test a denied action (aws iam create-user)."],
       ["Snapshot restore or CloudWatch may be blocked", "If so we show the error and ask the instructor for an approved alternative (docker stats, status checks)."],
       ["Credit runs out / forgotten resources", "Check the credit every session and delete volumes, snapshots and the bucket at the end."],
       ["Database data loss when the container is recreated", "Bind mount the PostgreSQL data folder to the EBS volume and test it (T3)."]],
      [5.5, 11.5])

h2("7. Team members and responsibilities")
table([["#", "Member (ID)", "Lead area", "What this person will do first"],
       ["1", "Mohamed Essam Mohamed (21100810)", "Solution architect / researcher", "Architecture diagram, the three design decisions, integration review"],
       ["2", "Youssef Mohammed Elbasosy (23101518)", "AWS compute & networking", "EC2 instance, custom VPC, subnets, route tables, security groups"],
       ["3", "Emadaldin Mohamed Emad Aref (23101425)", "Identity & storage", "LabRole permission matrix, EBS volume, S3 bucket, snapshots"],
       ["4", "Mohamed Abdin Hegazy (23101465)", "Docker & deployment", "Dockerfile, compose.yaml, health checks, bind mounts"],
       ["5", "Mohamed Mosad (23101471)", "Automation & cost", "AWS CLI scripts, monitoring, cost table, cleanup checklist"],
       ["6", "Youssef Hesham (23101520)", "Testing & documentation", "Test cases T1-T8, README, report, contribution log"]],
      [0.8, 5.4, 4.3, 6.5])
para("Everyone will also work on the code together and keep a personal contribution log in the repository.", before=4)

h2("8. Optional bonus: AI agent and MCP server")
para("If the core project is working first, we plan to try the optional bonus on the same stack. The inventory idea fits it well "
     "because the actions are simple. We would add a third container with an MCP server (Streamable HTTP) behind a Caddy reverse proxy "
     "on port 443. It would call the Flask app's API, not the database. Planned tools:")
bullet("search_items", " (read): find items by name or category.")
bullet("check_stock", " (read): quantity and location of one item.")
bullet("update_quantity", " (write): add or remove stock, with validation.")
para("Every request needs a bearer token, each token maps to one user, and an in-app agent will discover the tools from the server. "
     "The bonus needs a domain name and port 443 open, so we will ask the instructor before adding anything that could cost money. "
     "The core project does not depend on it.", before=2)

doc.core_properties.title = "Milestone A - Proposal"
doc.save(OUT)
print("ok")

