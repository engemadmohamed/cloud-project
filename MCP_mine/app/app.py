"""Inventory Manager - cloud project (Milestone C version).

Small Flask app: staff add/update items (with a photo), managers search the
stock and download a low-stock CSV report. Data lives in PostgreSQL.
Photos and reports are saved through storage.py (local folder or S3).
"""
import csv
import io
import logging
import os
import secrets
import time
from functools import wraps

import psycopg
from psycopg.rows import dict_row
from flask import (Flask, Response, abort, flash, g, redirect, render_template,
                   request, send_from_directory, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import storage

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024  # 3 MB upload limit
app.config["BONUS"] = os.environ.get("BONUS_ENABLED") == "1"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("inventory")

DB_DSN = (
    f"host={os.environ.get('DB_HOST', 'db')} port=5432 "
    f"dbname={os.environ['POSTGRES_DB']} user={os.environ['POSTGRES_USER']} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('staff', 'manager'))
);
CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    min_quantity INTEGER NOT NULL DEFAULT 5 CHECK (min_quantity >= 0),
    location TEXT NOT NULL,
    photo_key TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

SAMPLE_ITEMS = [  # synthetic test data only
    ("HDMI cable 2m", "Cables", 12, 5, "Shelf A1"),
    ("Arduino Uno board", "Lab parts", 3, 5, "Cabinet B2"),
    ("Whiteboard markers", "Stationery", 40, 10, "Shelf C1"),
    ("Raspberry Pi 4", "Lab parts", 2, 3, "Cabinet B3"),
]


def connect():
    return psycopg.connect(DB_DSN, row_factory=dict_row)


def init_db():
    """Create tables and seed users/items. Retries while the DB container starts."""
    for attempt in range(30):
        try:
            with connect() as conn:
                conn.execute(SCHEMA)
                if conn.execute("SELECT count(*) AS n FROM users").fetchone()["n"] == 0:
                    for user, pw_env, role in (("staff1", "STAFF_PASSWORD", "staff"),
                                               ("manager1", "MANAGER_PASSWORD", "manager")):
                        conn.execute(
                            "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
                            (user, generate_password_hash(os.environ[pw_env]), role))
                if conn.execute("SELECT count(*) AS n FROM items").fetchone()["n"] == 0:
                    for row in SAMPLE_ITEMS:
                        conn.execute(
                            "INSERT INTO items (name, category, quantity, min_quantity, location) "
                            "VALUES (%s, %s, %s, %s, %s)", row)
            log.info("database ready")
            return
        except psycopg.OperationalError as exc:
            log.warning("database not ready (%s), retrying", exc)
            time.sleep(2)
    raise RuntimeError("database never became ready")


# ---------- helpers ----------
def db():
    if "db" not in g:
        g.db = connect()
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def check_csrf():
    if request.method == "POST" and not request.path.startswith("/api/") and request.form.get("csrf") != session.get("csrf"):
        abort(400, "bad CSRF token")


def login_required(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            if "user" not in session:
                return redirect(url_for("login"))
            if roles and session["role"] not in roles:
                abort(403)
            return fn(*a, **kw)
        return wrapper
    return deco


def parse_item_form():
    """Validate the item form on the server. Returns (data, error)."""
    f = request.form
    name, category, location = f.get("name", "").strip(), f.get("category", "").strip(), f.get("location", "").strip()
    if not (1 <= len(name) <= 80 and 1 <= len(category) <= 40 and 1 <= len(location) <= 40):
        return None, "Name, category and location are required (max 80/40/40 characters)."
    try:
        quantity, min_q = int(f.get("quantity", "")), int(f.get("min_quantity", "5"))
    except ValueError:
        return None, "Quantity and minimum must be whole numbers."
    if not (0 <= quantity <= 100000 and 0 <= min_q <= 100000):
        return None, "Quantity must be between 0 and 100000."
    return dict(name=name, category=category, location=location, quantity=quantity, min_quantity=min_q), None


# ---------- routes ----------
@app.get("/health")
def health():
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
    except Exception as exc:  # noqa: BLE001
        log.error("health check failed: %s", exc)
        return {"status": "unhealthy"}, 503
    return {"status": "ok"}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        row = db().execute("SELECT * FROM users WHERE username = %s",
                           (request.form.get("username", ""),)).fetchone()
        if row and check_password_hash(row["password_hash"], request.form.get("password", "")):
            session.clear()
            session.update(user=row["username"], role=row["role"])
            log.info("login ok user=%s", row["username"])
            return redirect(url_for("index"))
        log.warning("login failed")
        flash("Wrong username or password.")
    return render_template("login.html")


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/")
@login_required()
def index():
    q = request.args.get("q", "").strip()
    cat = request.args.get("category", "").strip()
    sql, params = "SELECT * FROM items WHERE TRUE", []
    if q:
        sql += " AND name ILIKE %s"
        params.append(f"%{q}%")
    if cat:
        sql += " AND category = %s"
        params.append(cat)
    items = db().execute(sql + " ORDER BY name", params).fetchall()
    cats = [r["category"] for r in db().execute("SELECT DISTINCT category FROM items ORDER BY 1").fetchall()]
    return render_template("index.html", items=items, cats=cats, q=q, cat=cat)


@app.route("/items/new", methods=["GET", "POST"])
@login_required("staff")
def item_new():
    if request.method == "POST":
        data, err = parse_item_form()
        if err:
            flash(err)
            return render_template("item_form.html", item=request.form, title="Add item"), 400
        try:
            key = storage.save_photo(request.files.get("photo"))
        except ValueError as exc:
            flash(str(exc))
            return render_template("item_form.html", item=request.form, title="Add item"), 400
        row = db().execute(
            "INSERT INTO items (name, category, quantity, min_quantity, location, photo_key) "
            "VALUES (%(name)s, %(category)s, %(quantity)s, %(min_quantity)s, %(location)s, %(photo)s) RETURNING id",
            {**data, "photo": key}).fetchone()
        db().commit()
        log.info("item created id=%s by=%s", row["id"], session["user"])
        return redirect(url_for("item_view", item_id=row["id"]))
    return render_template("item_form.html", item={}, title="Add item")


@app.get("/items/")
def items_root():
    return redirect(url_for("index"))


@app.get("/items/<int:item_id>")
@login_required()
def item_view(item_id):
    item = db().execute("SELECT * FROM items WHERE id = %s", (item_id,)).fetchone()
    if not item:
        abort(404)
    return render_template("item.html", item=item, photo_url=storage.photo_url(item["photo_key"]))


@app.post("/items/<int:item_id>/quantity")
@login_required("staff")
def item_quantity(item_id):
    try:
        delta = int(request.form.get("delta", ""))
    except ValueError:
        abort(400, "delta must be a whole number")
    if abs(delta) > 100000:
        abort(400, "delta too large")
    # the CHECK constraint (quantity >= 0) rejects removing more than we have
    row = db().execute(
        "UPDATE items SET quantity = quantity + %s, updated_at = now() "
        "WHERE id = %s AND quantity + %s >= 0 RETURNING id", (delta, item_id, delta)).fetchone()
    db().commit()
    if not row:
        flash("Cannot remove more than the current stock.")
    else:
        log.info("quantity changed id=%s delta=%s by=%s", item_id, delta, session["user"])
    return redirect(url_for("item_view", item_id=item_id))


@app.get("/report/low-stock.csv")
@login_required("manager", "staff")
def low_stock_report():
    rows = db().execute("SELECT id, name, category, quantity, min_quantity, location "
                        "FROM items WHERE quantity <= min_quantity ORDER BY name").fetchall()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "name", "category", "quantity", "min_quantity", "location"])
    for r in rows:
        w.writerow([r[k] for k in ("id", "name", "category", "quantity", "min_quantity", "location")])
    if storage.BACKEND == "s3":
        # keep a copy in S3 (versioned) and send the user to a short-lived presigned URL
        key = storage.save_report(buf.getvalue().encode())
        log.info("report stored in s3 key=%s by=%s", key, session["user"])
        return redirect(storage.report_url(key))
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=low-stock.csv"})


@app.get("/photos/<path:key>")
@login_required()
def photo(key):
    return send_from_directory(storage.UPLOAD_DIR, key)


# ---------- optional bonus: token API + AI agent ----------
if os.environ.get("BONUS_ENABLED") == "1":
    from agent import run_agent
    from api import make_api, token_for

    app.register_blueprint(make_api(db))

    @app.route("/agent", methods=["GET", "POST"])
    @login_required()
    def agent_page():
        prompt, answer, tools, steps = "", "", [], []
        if request.method == "POST":
            prompt = request.form.get("prompt", "").strip()[:500]
            token = token_for(session["user"])
            if not token:
                answer = "No API token is configured for your user."
            elif prompt:
                try:
                    tools, steps, answer = run_agent(prompt, token)
                except Exception as exc:  # noqa: BLE001
                    log.error("agent failed: %s", type(exc).__name__)
                    answer = "The assistant is unavailable right now. Try again."
        return render_template("agent.html", prompt=prompt, answer=answer, tools=tools, steps=steps)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
