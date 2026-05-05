# mcp-databricks

A Python MCP (Model Context Protocol) server that exposes Databricks workspace functionality as tools to any MCP client (including Claude Code). Also includes a sample data pipeline that ingests NPM package dependency data into a Delta Lake medallion architecture.

---

## MCP Server

### Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
DATABRICKS_HOST=https://<workspace>.azuredatabricks.net
DATABRICKS_TOKEN=<personal-access-token>
```

### Running the server

```bash
python server.py
```

### Verifying connectivity

```bash
python test_connection.py
```

### Tools exposed

| Tool | Description |
|------|-------------|
| `whoami` | Returns the authenticated Databricks user |
| `list_clusters` | Lists all interactive clusters in the workspace |
| `list_jobs` | Lists all jobs in the workspace |
| `list_catalogs` | Lists Unity Catalog catalogs the user can access |
| `list_schemas(catalog)` | Lists schemas in a given catalog |
| `list_tables(catalog, schema)` | Lists tables in a given catalog and schema |
| `run_sql(statement, warehouse_id)` | Executes SQL on a SQL warehouse, returns rows as list of dicts |

### Registering with Claude Code

Add the following to your `.mcp.json` (do **not** commit this file — it contains secrets):

```json
{
  "mcpServers": {
    "databricks": {
      "command": "/path/to/.venv/bin/python",
      "args": ["/path/to/server.py"],
      "env": {
        "DATABRICKS_HOST": "https://<workspace>.azuredatabricks.net",
        "DATABRICKS_TOKEN": "<personal-access-token>"
      }
    }
  }
}
```

---

## How to use this MCP server

### Step 1 — Clone and install

```bash
git clone https://github.com/<your-org>/mcp-databricks-test.git
cd mcp-databricks-test

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2 — Configure credentials

Create a `.env` file (never commit this):

```
DATABRICKS_HOST=https://<your-workspace>.azuredatabricks.net
DATABRICKS_TOKEN=<your-personal-access-token>
```

To generate a token: Databricks UI → top-right avatar → **Settings** → **Developer** → **Access tokens** → **Generate new token**.

### Step 3 — Verify the connection

```bash
python test_connection.py
```

Expected output:
```
Connected as: Jane Doe (jane.doe@example.com)

Clusters (first 5):
  0123-456789-abc  my-cluster  state=RUNNING
...
```

### Step 4 — Register with your MCP client

**Claude Code (recommended)**

Create or edit `.mcp.json` in your project root:

```json
{
  "mcpServers": {
    "databricks": {
      "command": "/absolute/path/to/mcp-databricks-test/.venv/bin/python",
      "args": ["/absolute/path/to/mcp-databricks-test/server.py"],
      "env": {
        "DATABRICKS_HOST": "https://<workspace>.azuredatabricks.net",
        "DATABRICKS_TOKEN": "<your-token>"
      }
    }
  }
}
```

Then start (or restart) Claude Code — it will auto-detect the MCP server. You can now ask Claude things like:

- *"List my Databricks clusters"*
- *"What catalogs do I have access to?"*
- *"Run `SELECT * FROM cyber_prod.gold.package_dependency_report LIMIT 10` on warehouse `abc123`"*

**Other MCP clients**

Point any MCP-compatible client at `server.py` using the same environment variables. The server speaks the standard MCP protocol over stdio.

### Step 5 — (Optional) Run the data pipeline

If you want to populate the `cyber_prod` Delta Lake tables used in the gold-layer examples:

1. Upload `ingest_github_json_to_delta.py`, `build_silver_layer.py`, and `build_gold_layer.py` to your Databricks workspace as notebooks.
2. Run them in order against a cluster that has access to the `cyber_prod` catalog.
3. The gold table `cyber_prod.gold.package_dependency_report` will then be queryable via `run_sql`.

---

## Data Pipeline: NPM Package Dependency Analysis

A three-notebook Databricks pipeline that fetches NPM package metadata from GitHub and builds a medallion Delta Lake architecture for dependency analysis.

### Pipeline stages

```
GitHub (package.json / package-lock.json)
        │
        ▼
  [Raw Layer]  cyber_prod.raw
    package_json        — top-level project metadata
    package_lock        — all resolved packages with versions, integrity hashes
        │
        ▼
  [Silver Layer]  cyber_prod.silver
    package_dependencies — joined view: declared vs resolved deps, license, flags
        │
        ▼
  [Gold Layer]  cyber_prod.gold
    package_dependency_report — aggregated summary: counts by type, license inventory
```

### Notebooks

| File | Description |
|------|-------------|
| `ingest_github_json_to_delta.py` | Fetches `package.json` and `package-lock.json` from GitHub, writes raw Delta tables |
| `build_silver_layer.py` | Joins raw tables to produce `cyber_prod.silver.package_dependencies` |
| `build_gold_layer.py` | Aggregates silver into `cyber_prod.gold.package_dependency_report` |

These files use the `# Databricks notebook source` / `# MAGIC` format and are meant to be run as Databricks notebooks or jobs.

---

## Project structure

```
server.py                     # MCP server (FastMCP + Databricks SDK)
test_connection.py            # Smoke test for Databricks credentials
ingest_github_json_to_delta.py
build_silver_layer.py
build_gold_layer.py
requirements.txt
.env                          # gitignored — Databricks credentials
.mcp.json                     # gitignored — MCP client config with secrets
```

## Dependencies

```
databricks-sdk>=0.106.0
mcp>=1.27.0
httpx>=0.28.1
python-dotenv>=1.2.2
```
