import os
import json
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from databricks.sdk import WorkspaceClient

load_dotenv()

mcp = FastMCP("databricks")

_client: WorkspaceClient | None = None


def get_client() -> WorkspaceClient:
    global _client
    if _client is None:
        _client = WorkspaceClient(
            host=os.environ["DATABRICKS_HOST"],
            token=os.environ["DATABRICKS_TOKEN"],
        )
    return _client


# ---------------------------------------------------------------------------
# Identity
# ---------------------------------------------------------------------------

@mcp.tool()
def whoami() -> dict:
    """Return the currently authenticated Databricks user."""
    me = get_client().current_user.me()
    return {"user_name": me.user_name, "display_name": me.display_name}


# ---------------------------------------------------------------------------
# Compute
# ---------------------------------------------------------------------------

@mcp.tool()
def list_clusters() -> list[dict]:
    """List all interactive clusters in the workspace."""
    clusters = get_client().clusters.list()
    return [
        {
            "cluster_id": c.cluster_id,
            "cluster_name": c.cluster_name,
            "state": c.state.value if c.state else None,
            "spark_version": c.spark_version,
            "node_type_id": c.node_type_id,
        }
        for c in clusters
    ]


@mcp.tool()
def list_jobs() -> list[dict]:
    """List all jobs in the workspace."""
    jobs = get_client().jobs.list()
    return [
        {
            "job_id": j.job_id,
            "name": j.settings.name if j.settings else None,
            "creator_user_name": j.creator_user_name,
        }
        for j in jobs
    ]


# ---------------------------------------------------------------------------
# Unity Catalog
# ---------------------------------------------------------------------------

@mcp.tool()
def list_catalogs() -> list[str]:
    """List all Unity Catalog catalogs the current user can access."""
    return [c.name for c in get_client().catalogs.list() if c.name]


@mcp.tool()
def list_schemas(catalog: str) -> list[str]:
    """List all schemas in the given catalog.

    Args:
        catalog: Name of the Unity Catalog catalog.
    """
    return [s.name for s in get_client().schemas.list(catalog_name=catalog) if s.name]


@mcp.tool()
def list_tables(catalog: str, schema: str) -> list[dict]:
    """List all tables in the given catalog and schema.

    Args:
        catalog: Name of the Unity Catalog catalog.
        schema: Name of the schema.
    """
    tables = get_client().tables.list(catalog_name=catalog, schema_name=schema)
    return [
        {
            "name": t.name,
            "full_name": t.full_name,
            "table_type": t.table_type.value if t.table_type else None,
        }
        for t in tables
    ]


# ---------------------------------------------------------------------------
# SQL
# ---------------------------------------------------------------------------

@mcp.tool()
def run_sql(statement: str, warehouse_id: str) -> list[dict]:
    """Execute a SQL statement on a SQL warehouse and return rows as a list of dicts.

    Args:
        statement: The SQL statement to execute.
        warehouse_id: The ID of the SQL warehouse to run the statement on.
    """
    from databricks.sdk.service.sql import StatementState

    client = get_client()
    response = client.statement_execution.execute_statement(
        warehouse_id=warehouse_id,
        statement=statement,
        wait_timeout="30s",
    )

    if response.status and response.status.state != StatementState.SUCCEEDED:
        error = response.status.error
        raise RuntimeError(
            f"SQL failed [{response.status.state}]: {error.message if error else 'unknown error'}"
        )

    result = response.result
    manifest = response.manifest

    if not result or not result.data_array:
        return []

    columns = [col.name for col in (manifest.schema.columns if manifest and manifest.schema else [])]
    return [dict(zip(columns, row)) for row in result.data_array]


if __name__ == "__main__":
    mcp.run()
