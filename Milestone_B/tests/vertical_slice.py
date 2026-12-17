"""Milestone B vertical slice test (standard library only).

Usage:  python tests/vertical_slice.py [base_url]
Reads STAFF_PASSWORD / MANAGER_PASSWORD from .env (never prints them).
Checks: health, bad login, create item with photo, retrieve it, quantity update,
over-removal rejected, CSV report, manager cannot write, DB port not published.
"""
import http.cookiejar
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080").rstrip("/")
env = dict(l.split("=", 1) for l in Path(__file__).resolve().parent.parent.joinpath(".env").read_text().split() if "=" in l)
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


class Client:
    def __init__(self):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def req(self, path, data=None, files=None):
        headers, body = {}, None
        if files:
            b = uuid.uuid4().hex
            parts = []
            for k, v in (data or {}).items():
                parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
            for k, (fn, content, ctype) in files.items():
                parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{fn}"\r\n'
                             f'Content-Type: {ctype}\r\n\r\n'.encode() + content + b"\r\n")
            body = b"".join(parts) + f"--{b}--\r\n".encode()
            headers["Content-Type"] = f"multipart/form-data; boundary={b}"
        elif data is not None:
            body = urllib.parse.urlencode(data).encode()
        try:
            r = self.op.open(urllib.request.Request(BASE + path, data=body, headers=headers))
            return r.status, r.read().decode("utf-8", "replace"), r.geturl()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), path

    def csrf(self, path):
        _, html, _ = self.req(path)
        return re.search(r'name="csrf" value="([^"]+)"', html).group(1)

    def login(self, user, pw):
        return self.req("/login", {"csrf": self.csrf("/login"), "username": user, "password": pw})


# 1 health
s, body, _ = Client().req("/health")
check("T2 health endpoint", s == 200 and "ok" in body, body.strip())

# 2 bad login
c = Client()
s, body, _ = c.login("staff1", "wrong-password")
check("bad login rejected", "Wrong username or password" in body)

# 3 staff: create item with photo, then retrieve it
staff = Client()
s, body, url = staff.login("staff1", env["STAFF_PASSWORD"])
check("staff login", "Stock" in body)
name = f"Test item {uuid.uuid4().hex[:6]}"
png = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d4944415478da63f8cfc0f01f0005000201a7d9b3c50000000049454e44ae426082")
s, body, url = staff.req("/items/new", {"csrf": staff.csrf("/items/new"), "name": name, "category": "Test",
                                        "quantity": "4", "min_quantity": "5", "location": "Shelf T"},
                         files={"photo": ("p.png", png, "image/png")})
m = re.search(r"/items/(\d+)", url)
check("T1 create item (workflow 1)", bool(m) and name in body, url)
item_id = m.group(1)
photo = re.search(r'src="(/photos/[^"]+)"', body)
s, img, _ = staff.req(photo.group(1)) if photo else (0, "", "")
check("photo stored and served", s == 200)
s, body, _ = staff.req("/?q=" + name.split()[-1])
check("T1 retrieve via search", name in body)

# 4 quantity
s, body, _ = staff.req(f"/items/{item_id}/quantity", {"csrf": staff.csrf(f"/items/{item_id}"), "delta": "10"})
check("quantity +10", "Quantity:</b> 14" in body)
s, body, _ = staff.req(f"/items/{item_id}/quantity", {"csrf": staff.csrf(f"/items/{item_id}"), "delta": "-99"})
check("removing more than stock rejected", "Cannot remove more" in body and "Quantity:</b> 14" in body)

# 5 report + roles
s, csv_text, _ = staff.req("/report/low-stock.csv")
check("low-stock CSV report", s == 200 and "Arduino" in csv_text and name not in csv_text)
mgr = Client()
mgr.login("manager1", env["MANAGER_PASSWORD"])
s, body, _ = mgr.req("/report/low-stock.csv")
check("manager downloads report", s == 200 and body.startswith("id,name"))
s, _, _ = mgr.req("/items/new")
check("manager cannot add items (403)", s == 403, f"status={s}")
s, _, final_url = Client().req("/items/1")
check("anonymous redirected to login", final_url.endswith("/login"), final_url)

# 6 database port must not be published to the host
sock = socket.socket(); sock.settimeout(2)
blocked = sock.connect_ex(("127.0.0.1", 5432)) != 0
check("T6 database port 5432 not reachable from host", blocked)

print(f"\n{sum(results)}/{len(results)} checks passed")
sys.exit(0 if all(results) else 1)
