# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python MCP (Model Context Protocol) server that exposes Databricks workspace functionality as tools to any MCP client (including Claude Code itself). It uses the FastMCP framework over the Databricks Python SDK.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Credentials are loaded from `.env` (gitignored):
```
DATABRICKS_HOST=https://<workspace>.azuredatabricks.net
DATABRICKS_TOKEN=<personal-access-token>
```

## Common Commands

**Run the MCP server:**
```bash
python server.py
```

**Verify Databricks connectivity:**
```bash
python test_connection.py
```

## Architecture

`server.py` is the entire server — a single FastMCP instance (`mcp`) with a lazily-initialized `WorkspaceClient` singleton. Each `@mcp.tool()` function becomes a tool exposed to MCP clients.

**Tools exposed:**
- `whoami` — current authenticated user
- `list_clusters` / `list_jobs` — compute resources
- `list_catalogs` / `list_schemas` / `list_tables` — Unity Catalog browsing
- `run_sql(statement, warehouse_id)` — executes SQL on a SQL warehouse, returns rows as list of dicts

Authentication relies entirely on the Databricks SDK's default credential chain (reads `DATABRICKS_HOST` + `DATABRICKS_TOKEN` from environment/`.env`).

## Adding New Tools

Decorate a function with `@mcp.tool()` in `server.py`. The docstring becomes the tool description visible to MCP clients. Return types should be JSON-serializable (str, list, dict).