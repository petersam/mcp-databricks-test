"""Quick smoke-test: verifies Databricks connectivity and exercises each MCP tool."""
import json
from server import whoami, list_clusters, list_jobs, list_catalogs, list_schemas, list_tables

SEPARATOR = "-" * 60


def section(title: str) -> None:
    print(f"\n{SEPARATOR}\n{title}\n{SEPARATOR}")


def main() -> None:
    section("whoami")
    me = whoami()
    print(json.dumps(me, indent=2))

    section("list_catalogs")
    catalogs = list_catalogs()
    print(catalogs)

    section("list_schemas (cyber_prod)")
    schemas = list_schemas("cyber_prod")
    print(schemas)

    section("list_tables (cyber_prod.silver)")
    tables = list_tables("cyber_prod", "silver")
    print(json.dumps(tables, indent=2))

    section("list_clusters")
    clusters = list_clusters()
    print(json.dumps(clusters[:3], indent=2), "..." if len(clusters) > 3 else "")

    section("list_jobs")
    jobs = list_jobs()
    print(json.dumps(jobs[:3], indent=2), "..." if len(jobs) > 3 else "")

    print(f"\n{SEPARATOR}")
    print("All checks passed.")
    print(SEPARATOR)


if __name__ == "__main__":
    main()
