from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.platypus.flowables import Flowable

OUT = r"C:\Users\moham\Desktop\cloud_project\Milestone_A\Milestone_A_Proposal.pdf"

body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.6, leading=12.6, spaceAfter=4)
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=18, spaceAfter=2)
sub = ParagraphStyle("sub", fontName="Helvetica", fontSize=9.4, leading=12, textColor=colors.HexColor("#444444"), spaceAfter=6)
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11, leading=14, spaceBefore=6, spaceAfter=3)
bul = ParagraphStyle("bul", parent=body, leftIndent=12, bulletIndent=2, spaceAfter=2)
cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.6, leading=10.6)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold")
cap = ParagraphStyle("cap", fontName="Helvetica-Oblique", fontSize=8.2, leading=10, textColor=colors.HexColor("#444444"), spaceAfter=4)

def P(t, s=body): return Paragraph(t, s)
def B(t): return Paragraph(t, bul, bulletText="-")
def C(t, b=False): return Paragraph(t, cellb if b else cell)

def box(d, x, y, w, h, fill, stroke, label=None, size=7.5, bold=False, dash=None, lx=None, ly=None):
    r = Rect(x, y, w, h, fillColor=fill, strokeColor=stroke, strokeWidth=0.9)
    if dash: r.strokeDashArray = dash
    d.add(r)
    if label:
        for i, line in enumerate(label.split("\n")):
            d.add(String(x + w/2 if lx is None else lx, (y + h/2 + 3 + (len(label.split("\n"))-1)*4.5 - i*9) if ly is None else ly - i*9,
                         line, fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size, textAnchor="middle", fillColor=colors.black))

def arrow(d, x1, y1, x2, y2, col=colors.HexColor("#333333"), dash=None):
    l = Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=1)
    if dash: l.strokeDashArray = dash
    d.add(l)
    import math
    a = math.atan2(y2-y1, x2-x1); s = 4
    d.add(Polygon([x2, y2, x2 - s*math.cos(a-0.4), y2 - s*math.sin(a-0.4), x2 - s*math.cos(a+0.4), y2 - s*math.sin(a+0.4)],
                  fillColor=col, strokeColor=col, strokeWidth=0.3))

def diagram():
    W, H = 500, 232
    d = Drawing(W, H)
    grey = colors.HexColor("#f2f2f2"); blue = colors.HexColor("#e6eef8"); green = colors.HexColor("#e8f3e8")
    org = colors.HexColor("#fdf0e0"); red = colors.HexColor("#b03030")
    # AWS region frame
    box(d, 2, 2, 496, 228, colors.white, colors.HexColor("#777777"), dash=[3, 2])
    d.add(String(8, 219, "AWS Region us-east-1 (Learner Lab)", fontName="Helvetica-Bold", fontSize=7.5))
    # users
    box(d, 8, 120, 50, 36, grey, colors.black, "Staff and\nmanagers", 7)
    # IGW
    box(d, 80, 120, 42, 36, org, colors.black, "Internet\nGateway", 7)
    # VPC
    box(d, 135, 8, 245, 208, colors.white, colors.HexColor("#2a5ca8"))
    d.add(String(140, 205, "Custom VPC 10.0.0.0/16", fontName="Helvetica-Bold", fontSize=7.5, fillColor=colors.HexColor("#2a5ca8")))
    # public subnet
    box(d, 143, 70, 229, 128, blue, colors.HexColor("#2a5ca8"))
    d.add(String(148, 187, "Public subnet 10.0.1.0/24 (route 0.0.0.0/0 to IGW)", fontName="Helvetica", fontSize=6.8))
    # EC2
    box(d, 152, 78, 150, 100, colors.white, colors.black)
    d.add(String(158, 167, "EC2 t3.micro, Amazon Linux 2023", fontName="Helvetica-Bold", fontSize=6.8))
    d.add(String(158, 158, "SG: 80/443 open, 22 team IP only, no 5432", fontName="Helvetica", fontSize=6.3))
    box(d, 160, 112, 62, 36, green, colors.black, "Flask app\ncontainer", 7)
    box(d, 232, 112, 62, 36, green, colors.black, "PostgreSQL\ncontainer", 7)
    arrow(d, 222, 130, 232, 130)
    d.add(String(227, 102, "Compose network", fontName="Helvetica", fontSize=6, textAnchor="middle"))
    # EBS
    box(d, 312, 108, 52, 36, org, colors.black, "EBS 8 GB\n/data", 7)
    arrow(d, 294, 126, 312, 126)
    d.add(String(303, 132, "", fontName="Helvetica", fontSize=5))
    # snapshot
    box(d, 312, 78, 52, 18, grey, colors.black, "Snapshot", 6.5)
    arrow(d, 338, 108, 338, 96)
    # private subnet
    box(d, 143, 14, 229, 46, grey, colors.HexColor("#2a5ca8"), dash=[3, 2])
    d.add(String(148, 49, "Private subnet 10.0.2.0/24 (no route to IGW, no NAT)", fontName="Helvetica", fontSize=6.8))
    d.add(String(257, 28, "reserved for internal tier (optional DB EC2, bonus)", fontName="Helvetica-Oblique", fontSize=6.5, textAnchor="middle"))
    # S3
    box(d, 405, 120, 85, 50, org, colors.black, "S3 bucket\nversioning on\nBlock Public Access", 6.8)
    d.add(String(447, 108, "photos + reports", fontName="Helvetica", fontSize=6.3, textAnchor="middle"))
    # IAM
    box(d, 405, 40, 85, 36, grey, colors.black, "LabInstanceProfile\n(LabRole)", 6.8)
    # arrows
    arrow(d, 58, 138, 80, 138)
    arrow(d, 122, 138, 143, 138)
    arrow(d, 302, 150, 405, 150)
    d.add(String(352, 154, "", fontName="Helvetica", fontSize=6))
    d.add(String(375, 168, "boto3 via role,", fontName="Helvetica", fontSize=6, textAnchor="middle"))
    d.add(String(375, 161, "presigned GET", fontName="Helvetica", fontSize=6, textAnchor="middle"))
    arrow(d, 447, 76, 447, 120, dash=[2, 2])
    arrow(d, 405, 58, 302, 95, dash=[2, 2])
    d.add(String(8, 100, "Blocked on purpose:", fontName="Helvetica-Bold", fontSize=6.5, fillColor=red))
    d.add(String(8, 91, "internet to port 5432", fontName="Helvetica", fontSize=6.5, fillColor=red))
    d.add(String(8, 82, "SSH from other IPs", fontName="Helvetica", fontSize=6.5, fillColor=red))
    return d

def build():
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=14*mm, bottomMargin=13*mm,
                            title="Milestone A - Proposal", author="Team")
    s = []
    s.append(P("Cloud Computing Project - Milestone A: Proposal", sub))
    s.append(P("Inventory Manager for a Small Department Store Room on AWS", h1))
    s.append(P("Team number: 16 &nbsp;|&nbsp; Submitted: Week 11", sub))

    s.append(P("1. Problem statement", h2))
    s.append(P("Many small departments and student clubs still keep their stock (cables, lab parts, stationery, spare devices) in an "
               "Excel sheet or just in somebody's head. The sheet gets out of date, two people edit different copies, and nobody knows "
               "how many items are left until they go to the store room and look. Items also get lost because there is no photo or "
               "record of where they are kept. We want a small web application where every item is stored once with its quantity, "
               "location and photo, and where it is easy to see what is running low. We chose this topic because it needs a database "
               "that must not lose data, and it needs file storage for photos and reports, which fits EBS and S3 naturally."))

    s.append(P("2. Intended users", h2))
    s.append(B("<b>Store room staff</b> who add items, update quantities and check stock (main users)."))
    s.append(B("<b>Department managers</b> who search the stock and download the low-stock report."))
    s.append(P("All data in the project will be synthetic test data only.", body))

    s.append(P("3. Two key user workflows", h2))
    s.append(P("<b>Workflow 1 - Add or update an item.</b> A staff member opens the site, fills a form (name, category, quantity, "
               "location) and uploads a photo. The Flask app saves the record in PostgreSQL and uploads the photo to S3. "
               "Later they can change the quantity when stock is used or refilled."))
    s.append(P("<b>Workflow 2 - Search stock and get a report.</b> A manager searches or filters by name/category, opens an item and sees "
               "its photo (through a short-lived presigned URL), then clicks a button to export a low-stock CSV report. "
               "The report is saved in S3 and downloaded with a presigned URL. All records are still there after a container restart."))

    s.append(P("4. Initial architecture", h2))
    s.append(P("We follow the reference pattern in the project brief: one EC2 instance in the public subnet runs both containers with "
               "Docker Compose. The database port is never published to the host and the security group has no rule for 5432, "
               "so PostgreSQL can only be reached from the app container. Database files live on a separate EBS volume mounted at /data. "
               "Item photos and exported reports go to S3 (versioning on, Block Public Access on) and the app uses the instance profile, so no access keys are stored anywhere."))
    s.append(Spacer(1, 3))
    s.append(diagram())
    s.append(P("Figure 1. Planned architecture (this is the plan, nothing is deployed yet). The private subnet is created and documented but "
               "does not host the Compose stack because there is no NAT Gateway.", cap))

    s.append(P("5. Preliminary AWS cost estimate", h2))
    s.append(P("Region us-east-1, on-demand prices as we currently understand them. We assume about 60 hours of EC2 runtime over the "
               "project (several 4-hour lab sessions). These are <b>estimates</b> and we will recheck them with the AWS Pricing Calculator.", body))
    s.append(Spacer(1, 1))
    rows = [[C("Item", True), C("Assumption", True), C("Estimated cost", True)],
            [C("EC2 t3.micro"), C("60 h x about $0.0104/h"), C("$0.62")],
            [C("Root EBS (gp3)"), C("8 GB, 1 month"), C("$0.64")],
            [C("Data EBS (gp3)"), C("8 GB, 1 month"), C("$0.64")],
            [C("EBS snapshots"), C("about 2 GB used, 2 snapshots"), C("$0.20")],
            [C("S3 storage + requests"), C("under 1 GB of photos and reports"), C("under $0.05")],
            [C("Public IPv4 address"), C("60 h x about $0.005/h"), C("$0.30")],
            [C("Data transfer out"), C("small demo traffic"), C("about $0")],
            [C("Total", True), C("", True), C("about $2.5", True)]]
    t = Table(rows, colWidths=[42*mm, 85*mm, 40*mm])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#999999")),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9e9e9")),
                           ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#f4f4f4")),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    s.append(t)
    s.append(Spacer(1, 4))
    s.append(P("We will not use Elastic IPs, NAT Gateways or any other paid service without asking the instructor first, and we will "
               "stop or delete everything using a cleanup checklist at the end.", body))

    s.append(P("6. Main risks", h2))
    risks = [
        ("Lab sessions end after 4 hours", "EC2 stops and the public IP changes. Keep everything in Git, script the deployment, note the new IP each time."),
        ("IAM creation is blocked", "We cannot make our own roles. We will use LabRole, document its policy and test a denied action (aws iam create-user)."),
        ("Snapshot restore or CloudWatch may be blocked", "If so we show the error and ask the instructor for an approved alternative (docker stats, status checks)."),
        ("Credit runs out / forgotten resources", "Check the credit every session and delete volumes, snapshots and the bucket at the end."),
        ("Database data loss when the container is recreated", "Bind mount the PostgreSQL data folder to the EBS volume and test it (T3)."),
    ]
    rr = [[C("Risk", True), C("What we plan to do", True)]] + [[C(a), C(b)] for a, b in risks]
    t2 = Table(rr, colWidths=[55*mm, 112*mm])
    t2.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#999999")),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9e9e9")),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    s.append(t2)

    s.append(P("7. Team members and responsibilities", h2))
    team = [[C("#", True), C("Member (ID)", True), C("Lead area", True), C("What this person will do first", True)],
            [C("1"), C("Mohamed Essam Mohamed (21100810)"), C("Solution architect / researcher"), C("Architecture diagram, the three design decisions, integration review")],
            [C("2"), C("Youssef Mohammed Elbasosy (23101518)"), C("AWS compute &amp; networking"), C("EC2 instance, custom VPC, subnets, route tables, security groups")],
            [C("3"), C("Emadaldin Mohamed Emad Aref (23101425)"), C("Identity &amp; storage"), C("LabRole permission matrix, EBS volume, S3 bucket, snapshots")],
            [C("4"), C("Mohamed Abdin Hegazy (23101465)"), C("Docker &amp; deployment"), C("Dockerfile, compose.yaml, health checks, bind mounts")],
            [C("5"), C("Mohamed Mosad (23101471)"), C("Automation &amp; cost"), C("AWS CLI scripts, monitoring, cost table, cleanup checklist")],
            [C("6"), C("Youssef Hesham (23101520)"), C("Testing &amp; documentation"), C("Test cases T1-T8, README, report, contribution log")]]
    t3 = Table(team, colWidths=[7*mm, 52*mm, 42*mm, 66*mm])
    t3.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#999999")),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9e9e9")),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    s.append(t3)
    s.append(Spacer(1, 3))
    s.append(P("Everyone will also work on the code together and keep a personal contribution log in the repository.", body))

    s.append(P("8. Optional bonus: AI agent and MCP server", h2))
    s.append(P("If the core project is working first, we plan to try the optional bonus on the same stack. The inventory idea fits it well "
               "because the actions are simple. We would add a third container with an MCP server (Streamable HTTP) behind a Caddy "
               "reverse proxy on port 443. It would call the Flask app's API, not the database. Planned tools:", body))
    s.append(B("<b>search_items</b> (read): find items by name or category."))
    s.append(B("<b>check_stock</b> (read): quantity and location of one item."))
    s.append(B("<b>update_quantity</b> (write): add or remove stock, with validation."))
    s.append(P("Every request needs a bearer token, each token maps to one user, and an in-app agent will discover the tools from the "
               "server. The bonus needs a domain name and port 443 open, so we will ask the instructor before adding anything that "
               "could cost money. The core project does not depend on it.", body))
    i0 = next(i for i, f in enumerate(s) if isinstance(f, Paragraph) and f.text.startswith("5. Preliminary"))
    i1 = s.index(t)
    s[i0:i1+1] = [KeepTogether(s[i0:i1+1])]
    doc.build(s)

build()
print("ok")

