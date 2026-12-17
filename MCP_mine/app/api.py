"""Token-protected JSON API used by the MCP server. Roles and validation are enforced here."""
import hmac
import logging
import os

from flask import Blueprint, g, jsonify, request

log = logging.getLogger("inventory.api")
MAX_QTY = 100000
COLS = "id, name, category, quantity, min_quantity, location"


def load_tokens():
    """API_TOKENS="staff1:<token>,manager1:<token>" -> [(token, username)]."""
    pairs = (p.strip().split(":", 1) for p in os.environ.get("API_TOKENS", "").split(",") if ":" in p)
    return [(tok, user) for user, tok in pairs if len(tok) >= 24]


def token_for(username):
    return next((t for t, u in load_tokens() if u == username), None)


def is_int(v, lo, hi):
    return type(v) is int and lo <= v <= hi


def make_api(db):
    api = Blueprint("api", __name__, url_prefix="/api")

    def fail(status, message):
        return jsonify(error=message), status

    @api.before_request
    def authenticate():
        sent = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
        user = next((u for t, u in load_tokens() if hmac.compare_digest(t.encode(), sent.encode())), None)
        row = user and db().execute("SELECT username, role FROM users WHERE username = %s", (user,)).fetchone()
        if not row:
            return fail(401, "missing or invalid token")
        g.api_user = row

    @api.after_request
    def audit(resp):
        user = g.get("api_user")
        log.info("api %s %s user=%s status=%s", request.method, request.path,
                 user["username"] if user else "-", resp.status_code)
        return resp

    @api.get("/me")
    def me():
        return jsonify(g.api_user)

    @api.get("/items")
    def search():
        q = request.args.get("q", "").strip()
        category = request.args.get("category", "").strip()
        if len(q) > 80 or len(category) > 40:
            return fail(422, "search text too long")
        sql, params = f"SELECT {COLS} FROM items WHERE TRUE", []
        if q:
            sql += " AND strpos(lower(name), lower(%s)) > 0"
            params.append(q)
        if category:
            sql += " AND lower(category) = lower(%s)"
            params.append(category)
        if request.args.get("low") == "1":
            sql += " AND quantity <= min_quantity"
        return jsonify(items=db().execute(sql + " ORDER BY name LIMIT 100", params).fetchall())

    @api.get("/items/<int:item_id>")
    def one(item_id):
        row = db().execute(f"SELECT {COLS} FROM items WHERE id = %s", (item_id,)).fetchone()
        return jsonify(row) if row else fail(404, "item not found")

    def staff_body():
        if g.api_user["role"] != "staff":
            return None, fail(403, "this token is read-only (staff role required)")
        body = request.get_json(silent=True)
        return (body, None) if isinstance(body, dict) else (None, fail(422, "JSON object required"))

    @api.post("/items")
    def create():
        body, error = staff_body()
        if error:
            return error
        data = {}
        for key, limit in (("name", 80), ("category", 40), ("location", 40)):
            value = body.get(key)
            if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit or "\x00" in value:
                return fail(422, f"{key} must be 1-{limit} characters")
            data[key] = value.strip()
        for key, default in (("quantity", None), ("min_quantity", 5)):
            data[key] = body.get(key, default)
            if not is_int(data[key], 0, MAX_QTY):
                return fail(422, f"{key} must be a whole number from 0 to {MAX_QTY}")
        row = db().execute(
            "INSERT INTO items (name, category, quantity, min_quantity, location) VALUES "
            f"(%(name)s, %(category)s, %(quantity)s, %(min_quantity)s, %(location)s) RETURNING {COLS}", data).fetchone()
        db().commit()
        return jsonify(row), 201

    @api.post("/items/<int:item_id>/quantity")
    def change(item_id):
        body, error = staff_body()
        if error:
            return error
        delta = body.get("delta")
        if not is_int(delta, -MAX_QTY, MAX_QTY) or delta == 0:
            return fail(422, "delta must be a non-zero whole number")
        row = db().execute(
            "UPDATE items SET quantity = quantity + %s, updated_at = now() "
            f"WHERE id = %s AND quantity + %s BETWEEN 0 AND {MAX_QTY} RETURNING {COLS}",
            (delta, item_id, delta)).fetchone()
        db().commit()
        return jsonify(row) if row else fail(409, "item not found or stock would go out of range")

    return api
