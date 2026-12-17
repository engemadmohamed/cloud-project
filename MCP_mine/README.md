# Inventory Manager: AI Agent + MCP bonus

The core application plus an MCP server, an in-app agent and HTTPS. The core still runs alone with `compose.yaml`.

## Architecture
```mermaid
flowchart LR
  Claude -->|HTTPS 443 + Bearer| Caddy
  Codex -->|HTTPS 443 + Bearer| Caddy
  U[Browser] -->|session login| Caddy
  subgraph EC2["EC2, public subnet, security group: 80, 443, SSH from admin IP"]
    Caddy[Caddy reverse proxy] -->|/mcp| MCP[MCP server, checks token]
    Caddy --> App[Flask app + API, roles and validation]
    App -->|agent, Bearer| MCP
    MCP -->|API, Bearer| App
    App --> DB[(PostgreSQL on EBS, not published)]
  end
  App --> S3[(S3 via instance role)]
  App --> LLM[Gemini API]
```

Repository: https://github.com/engemadmohamed/cloud-project

## Prerequisites and variables
Docker Compose 2.24+, a DuckDNS subdomain, a Gemini API key. Variables are in `.env.example`:
`MCP_DOMAIN`, `API_TOKENS` (`user:token`, create each with `openssl rand -hex 24`), `GEMINI_API_KEY`, `AGENT_MODEL`.

## Run locally
    cp .env.example .env    # replace every CHANGE_ME
    docker compose -f compose.yaml -f compose.bonus.yaml -f compose.local.yaml up -d --build db app mcp
App: `http://localhost:8000`, MCP: `http://localhost:8001/mcp`. Caddy is left out because certificates need a public domain.

## Deploy (AWS CloudShell)
Deploy the core (`Milestone_C`) first, then:

    bash aws/deploy_bonus.sh ../Milestone_C/aws your-name

MCP URL: `https://your-name.duckdns.org/mcp`

## Tools
| Tool | Input | Type |
|---|---|---|
| search_items: search by name or category | query?, category? (strings) | read |
| get_item: one item | item_id (int) | read |
| list_low_stock: items at or below minimum | none | read |
| create_item: add an item | name, category, location, quantity, min_quantity? | write (staff) |
| update_quantity: add or remove stock | item_id, delta (int) | write (staff) |

`staff1` can read and write; `manager1` is read-only. Inventory is shared by the organisation, so access is scoped by role.

## Claude
Settings, Connectors, add custom connector with the URL above. Sign-in method **API key**, Send as **Authorization: Bearer**, paste the token.

## Codex
    export INVENTORY_MCP_TOKEN="<token>"
In `~/.codex/config.toml`:

    [mcp_servers.inventory]
    url = "https://your-name.duckdns.org/mcp"
    bearer_token_env_var = "INVENTORY_MCP_TOKEN"

Run `codex`, then `/mcp`.

## Tests
With the stack running: `python tests/test_bonus.py` with `MCP_URL`, `STAFF_TOKEN`, `MANAGER_TOKEN` set (needs `mcp<2`).

## Troubleshooting
- 401: token missing, wrong, or not in `API_TOKENS`.
- 421: `MCP_DOMAIN` does not match the URL.
- No certificate: DNS must point to the current IP, ports 80/443 open (`docker compose logs caddy`). After a stop/start, run the deploy script again.
- Agent unavailable: check the Gemini key and quota (`docker compose logs app`).
