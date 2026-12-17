"""Run against a running stack. Env: APP_API_URL, MCP_URL, STAFF_TOKEN, MANAGER_TOKEN."""
import asyncio
import json
import os

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

URL = os.environ.get("MCP_URL", "http://localhost:8001/mcp")


def check(label, ok):
    print("PASS" if ok else "FAIL", label)
    assert ok, label


async def call(token, name=None, args=None):
    async with streamablehttp_client(URL, headers={"Authorization": f"Bearer {token}"}) as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            if not name:
                return [t.name for t in (await s.list_tools()).tools]
            res = await s.call_tool(name, args or {})
            return res.isError, res.content[0].text


async def main():
    staff, manager = os.environ["STAFF_TOKEN"], os.environ["MANAGER_TOKEN"]
    for label, headers in (("missing token", {}), ("wrong token", {"Authorization": "Bearer nope"})):
        check(f"401 on {label}", httpx.post(URL, json={}, headers=headers).status_code == 401)
    check("5 tools discovered", len(await call(staff)) == 5)
    err, text = await call(staff, "create_item", {"name": "Test cable", "category": "Cables",
                                                  "location": "A1", "quantity": 2})
    check("staff creates item", not err)
    item = json.loads(text)["id"]
    err, text = await call(staff, "update_quantity", {"item_id": item, "delta": 3})
    check("chained update", not err and json.loads(text)["quantity"] == 5)
    err, text = await call(staff, "search_items", {"query": "test cable"})
    check("search finds item", not err and "Test cable" in text)
    check("low stock list", not (await call(staff, "list_low_stock"))[0])
    check("manager reads", not (await call(manager, "get_item", {"item_id": item}))[0])
    err, text = await call(manager, "update_quantity", {"item_id": item, "delta": 1})
    check("manager write denied", err and "403" in text)
    check("stock cannot go negative", (await call(staff, "update_quantity", {"item_id": item, "delta": -99}))[0])
    check("invalid input rejected", (await call(staff, "get_item", {"item_id": -1}))[0])


asyncio.run(main())
