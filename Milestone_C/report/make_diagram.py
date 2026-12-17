"""Draws the final architecture diagram (real resources of the deployment) -> architecture_diagram.png"""
import math
import os
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon, Circle
from reportlab.graphics import renderPDF
from reportlab.lib import colors

W, H = 780, 500
d = Drawing(W, H)
BLK = colors.black
BLUE = colors.HexColor("#2a5ca8")
GREY = colors.HexColor("#f2f2f2")
LBLUE = colors.HexColor("#e6eef8")
GREEN = colors.HexColor("#e8f3e8")
ORG = colors.HexColor("#fdf0e0")
PURP = colors.HexColor("#efe8f6")
RED = colors.HexColor("#b03030")


def box(x, y, w, h, fill, stroke=BLK, dash=None, sw=0.9):
    r = Rect(x, y, w, h, fillColor=fill, strokeColor=stroke, strokeWidth=sw)
    if dash:
        r.strokeDashArray = dash
    d.add(r)


def txt(x, y, s, size=7, bold=False, anchor="start", color=BLK, italic=False):
    font = "Helvetica-BoldOblique" if (bold and italic) else "Helvetica-Bold" if bold else "Helvetica-Oblique" if italic else "Helvetica"
    d.add(String(x, y, s, fontName=font, fontSize=size, textAnchor=anchor, fillColor=color))


def lines(x, y, rows, size=7, anchor="middle", bold_first=True, gap=9):
    for i, s in enumerate(rows):
        txt(x, y - i * gap, s, size, bold=(bold_first and i == 0), anchor=anchor)


def arrow(pts, col=colors.HexColor("#222222"), dash=None, head=True, sw=1.1):
    for a, b in zip(pts[:-1], pts[1:]):
        l = Line(a[0], a[1], b[0], b[1], strokeColor=col, strokeWidth=sw)
        if dash:
            l.strokeDashArray = dash
        d.add(l)
    if head:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        a = math.atan2(y2 - y1, x2 - x1)
        s = 5
        d.add(Polygon([x2, y2, x2 - s * math.cos(a - 0.4), y2 - s * math.sin(a - 0.4),
                       x2 - s * math.cos(a + 0.4), y2 - s * math.sin(a + 0.4)], fillColor=col, strokeColor=col, strokeWidth=0.3))


def num(x, y, n):
    d.add(Circle(x, y, 6.2, fillColor=colors.HexColor("#c0392b"), strokeColor=colors.HexColor("#c0392b")))
    txt(x, y - 2.6, str(n), 7.5, bold=True, anchor="middle", color=colors.white)


# frames
box(3, 3, W - 6, H - 6, colors.white, colors.HexColor("#777777"), dash=[3, 2])
txt(10, H - 13, "AWS Region us-east-1 (AWS Academy Learner Lab)  -  Availability Zone us-east-1a", 8, bold=True)

# outside left
box(12, 330, 78, 44, GREY)
lines(51, 358, ["Staff and", "managers", "(web browser)"], 7, bold_first=False)
box(12, 190, 78, 44, GREY)
lines(51, 218, ["Team admin", "(SSH from 2", "allowed IPs)"], 7, bold_first=False)
box(110, 330, 62, 44, ORG)
lines(141, 358, ["Internet", "Gateway", "igw-019d..."], 7, bold_first=False)

# VPC
box(190, 12, 420, 440, colors.white, BLUE, sw=1.4)
txt(198, 438, "VPC inventory-mgr-vpc   10.0.0.0/16", 8, bold=True, color=BLUE)

# public subnet
box(198, 150, 404, 276, LBLUE, BLUE)
txt(204, 414, "Public subnet 10.0.1.0/24   (route table: 0.0.0.0/0 -> Internet Gateway)", 7, bold=True)

# EC2
box(206, 160, 256, 244, colors.white, BLK, sw=1.2)
txt(212, 391, "EC2 t3.micro  (Amazon Linux 2023)", 7.5, bold=True)
txt(212, 381, "instance i-0d1d2fdb8f3022ebc", 6.5)
box(212, 332, 244, 38, ORG, colors.HexColor("#999999"))
txt(218, 361, "Security group inventory-mgr-app-sg", 6.8, bold=True)
txt(218, 351, "IN: TCP 80 from 0.0.0.0/0 | TCP 22 from 2 admin IPs /32", 6.3)
txt(218, 342, "No rule for 5432 (database port is closed)", 6.3, color=RED)
box(212, 168, 244, 156, colors.HexColor("#fafafa"), colors.HexColor("#555555"), dash=[3, 2])
txt(218, 198, "Docker Compose stack (network: backend)", 6.8, bold=True)
box(222, 232, 92, 66, GREEN)
lines(268, 286, ["app container", "Flask + gunicorn", "non-root user", "health check", "port 8000 -> host 80"], 6.5)
box(352, 232, 92, 66, GREEN)
lines(398, 286, ["db container", "PostgreSQL 16", "health check", "port 5432 NOT", "published"], 6.5)
arrow([(314, 265), (352, 265)])
arrow([(352, 258), (314, 258)])
num(333, 281, 2)
txt(333, 224, "Compose network only", 6, anchor="middle", italic=True)
txt(333, 216, "(app reaches db:5432)", 6, anchor="middle", italic=True)
txt(218, 178, "restart: unless-stopped | .env created on the server (not in Git)", 6.1, italic=True)

# EBS + snapshot
box(480, 262, 110, 54, ORG)
lines(535, 304, ["EBS data volume", "gp3 8 GiB, xfs", "mounted at /data", "vol-000a24b1..."], 6.8)
box(480, 205, 110, 40, GREY)
lines(535, 234, ["EBS snapshot", "snap-0455300e...", "(restore tested)"], 6.5)
arrow([(444, 265), (480, 285)])
num(462, 290, 3)
txt(535, 252, "/data/postgres", 6.2, anchor="middle", italic=True)
arrow([(535, 262), (535, 245)])

# private subnet
box(198, 20, 404, 112, GREY, BLUE, dash=[3, 2])
txt(204, 120, "Private subnet 10.0.2.0/24   (route table: local only, NO route to the Internet Gateway, no NAT)", 7, bold=True)
txt(400, 78, "Created and documented as the placement for internal-tier resources.", 6.8, anchor="middle", italic=True)
txt(400, 68, "Not used for the Compose stack: without NAT it could not pull images.", 6.8, anchor="middle", italic=True)

# right side: S3 and IAM
box(630, 262, 142, 96, ORG)
lines(701, 342, ["Amazon S3 bucket", "inventory-mgr-<account>-29893", "Versioning: Enabled", "Block Public Access: On", "photos/   reports/low-stock.csv"], 6.6)
box(630, 150, 142, 58, PURP)
lines(701, 194, ["IAM instance profile", "LabInstanceProfile (LabRole)", "temporary role credentials,", "no access keys anywhere"], 6.6)

# arrows
arrow([(90, 352), (110, 352)])
num(100, 366, 1)
txt(141, 322, "TCP 80 (HTTP)", 6.5, anchor="middle")
# 1: IGW -> app container
arrow([(172, 352), (194, 352), (194, 282), (222, 282)])
# 4: app -> S3 (upload, via role), runs in the gap between the security group and the Compose box
arrow([(290, 298), (290, 328), (630, 328)])
num(545, 328, 4)
txt(546, 336, "S3 API over HTTPS (role)", 6, anchor="middle")
# IAM -> EC2 dashed
arrow([(630, 175), (462, 175)], dash=[3, 2])
txt(546, 164, "role credentials from instance metadata", 6, anchor="middle", italic=True)
# 5: S3 -> users (presigned URL), route along the top
arrow([(701, 358), (701, 466), (51, 466), (51, 374)], dash=[4, 2])
num(640, 466, 5)
txt(380, 472, "photo / report downloaded straight from S3 with a presigned URL (expires after 300 s)", 6.5, anchor="middle")
# 6: admin SSH
arrow([(90, 212), (206, 212)])
num(148, 212, 6)
txt(148, 200, "SSH 22", 6.3, anchor="middle")

# legend (blocked)
txt(12, 160, "Blocked on purpose (tested):", 6.8, bold=True, color=RED)
txt(12, 150, "- internet -> port 5432", 6.5, color=RED)
txt(12, 141, "- SSH from other IPs", 6.5, color=RED)
txt(12, 132, "- 5432 not published on host", 6.5, color=RED)
txt(12, 112, "Data flows:", 6.8, bold=True)
for i, s in enumerate(["1 browser -> app (port 80)", "2 app -> db (Compose network)", "3 db files -> EBS /data",
                       "4 app -> S3 (role)", "5 browser <- S3 (presigned URL)", "6 admin -> EC2 (SSH)"]):
    txt(12, 102 - i * 9, s, 6.3)

out = os.path.dirname(os.path.abspath(__file__))
pdf = os.path.join(out, "architecture_diagram.pdf")
renderPDF.drawToFile(d, pdf)
import fitz
doc = fitz.open(pdf)
doc[0].get_pixmap(dpi=220).save(os.path.join(out, "architecture_diagram.png"))
print("ok")
