"""Inventory MCP server (Streamable HTTP, /mcp). Calls the app API; never touches the database."""
import logging
import os
from typing import Annotated

import httpx
import uvicorn
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import Field
from starlette.responses import JSONResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("mcp-inventory")
API = os.environ.get("APP_API_URL", "http://app:8000")
DOMAIN = os.environ.get("MCP_DOMAIN", "localhost")

mcp = FastMCP("inventory", stateless_http=True, json_response=True,
              transport_security=TransportSecuritySettings(
                  allowed_hosts=[DOMAIN, f"{DOMAIN}:*", "mcp:*", "localhost:*", "127.0.0.1:*"],
                  allowed_origins=[f"https://{DOMAIN}", "https://claude.ai"]))

ItemId = Annotated[int, Field(ge=1, le=2147483647, description="Item id from search_items")]
Name = Annotated[str, Field(min_length=1, max_length=80)]
Short = Annotated[str, Field(min_length=1, max_length=40)]


async def api(ctx: Context, tool: str, method: str, path: str, **kw):
    auth = ctx.request_context.request.headers.get("authorization", "")
    async with httpx.AsyncClient(base_url=API, timeout=15) as http:
        r = await http.request(method, path, headers={"Authorization": auth}, **kw)
    log.info("tool=%s user=%s status=%s", tool, ctx.request_context.request.scope.get("user_name", "-"), r.status_code)
    if r.status_code >= 400:
        raise ValueError(f"HTTP {r.status_code}: {r.json().get('error', 'request failed')}")
    return r.json()


@mcp.tool()
async def search_items(ctx: Context, query: Annotated[str, Field(max_length=80)] = "",
                       category: Annotated[str, Field(max_length=40)] = "") -> dict:
    """Search inventory items by part of the name and/or exact category. Empty values list all items (read)."""
    return await api(ctx, "search_items", "GET", "/api/items", params={"q": query, "category": category})


@mcp.tool()
async def get_item(ctx: Context, item_id: ItemId) -> dict:
    """Get stock, minimum and location of one item by id (read)."""
    return await api(ctx, "get_item", "GET", f"/api/items/{item_id}")


@mcp.tool()
async def list_low_stock(ctx: Context) -> dict:
    """List items whose quantity is at or below their minimum (read)."""
    return await api(ctx, "list_low_stock", "GET", "/api/items", params={"low": "1"})


@mcp.tool()
async def create_item(ctx: Context, name: Name, category: Short, location: Short,
                      quantity: Annotated[int, Field(ge=0, le=100000)],
                      min_quantity: Annotated[int, Field(ge=0, le=100000)] = 5) -> dict:
    """Create a new inventory item. Staff only (write). Search first to avoid duplicates."""
    return await api(ctx, "create_item", "POST", "/api/items", json=dict(
        name=name, category=category, location=location, quantity=quantity, min_quantity=min_quantity))


@mcp.tool()
async def update_quantity(ctx: Context, item_id: ItemId,
                          delta: Annotated[int, Field(ge=-100000, le=100000,
                                                      description="Positive adds stock, negative removes")]) -> dict:
    """Add or remove stock of an item. Staff only (write)."""
    return await api(ctx, "update_quantity", "POST", f"/api/items/{item_id}/quantity", json={"delta": delta})


class BearerAuth:
    """Reject any request without a valid token; log who calls which tool."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        if scope["path"] == "/health":
            return await JSONResponse({"status": "ok"})(scope, receive, send)
        auth = dict(scope["headers"]).get(b"authorization", b"").decode("latin-1")
        try:
            async with httpx.AsyncClient(timeout=10) as http:
                r = await http.get(f"{API}/api/me", headers={"Authorization": auth})
        except (httpx.HTTPError, UnicodeError):
            return await JSONResponse({"error": "auth service unavailable"}, 503)(scope, receive, send)
        if r.status_code != 200:
            log.warning("rejected request: invalid or missing token")
            return await JSONResponse({"error": "unauthorized"}, 401,
                                      headers={"WWW-Authenticate": "Bearer"})(scope, receive, send)
        scope["user_name"] = r.json()["username"]
        return await self.app(scope, receive, send)


if __name__ == "__main__":
    uvicorn.run(BearerAuth(mcp.streamable_http_app()), host="0.0.0.0", port=8001)
