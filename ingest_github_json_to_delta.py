# Databricks notebook source
# MAGIC %md
# MAGIC # Ingest GitHub JSON to Delta Tables
# MAGIC Fetches `package.json` and `package-lock.json` from GitHub and writes them
# MAGIC as Delta tables into `cyber_prod.raw`.

# COMMAND ----------

import requests
import json
import pandas as pd
from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()

# Source URLs
LOCK_URL = "https://raw.githubusercontent.com/petersam/snyk-security-lab/refs/heads/main/package-lock.json"
PKG_URL  = "https://raw.githubusercontent.com/petersam/snyk-security-lab/main/package.json"

TARGET_CATALOG = "cyber_prod"
TARGET_SCHEMA  = "raw"

# COMMAND ----------

# Fetch JSON
lock_data = requests.get(LOCK_URL).json()
pkg_data  = requests.get(PKG_URL).json()

print(f"package.json keys      : {list(pkg_data.keys())}")
print(f"package-lock.json keys : {list(lock_data.keys())}")
print(f"packages in lock       : {len(lock_data.get('packages', {}))}")

# COMMAND ----------

# 1. package.json -> Delta table
def flatten_for_df(d):
    return {
        k: json.dumps(v) if isinstance(v, (dict, list)) else (str(v) if v is not None else None)
        for k, v in d.items()
    }

pkg_df = spark.createDataFrame(pd.DataFrame([flatten_for_df(pkg_data)]))

pkg_df.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable(f"{TARGET_CATALOG}.{TARGET_SCHEMA}.package_json")

print(f"package_json written: {pkg_df.count()} row(s)")

# COMMAND ----------

# 2. package-lock.json packages -> Delta table
packages = lock_data.get("packages", {})
rows = []
for pkg_path, meta in packages.items():
    rows.append({
        "package_path":      pkg_path if pkg_path else "(root)",
        "name":              meta.get("name"),
        "version":           meta.get("version"),
        "resolved":          meta.get("resolved"),
        "integrity":         meta.get("integrity"),
        "dev":               str(meta.get("dev", False)),
        "peer":              str(meta.get("peer", False)),
        "optional":          str(meta.get("optional", False)),
        "dependencies":      json.dumps(meta.get("dependencies", {})),
        "peer_dependencies": json.dumps(meta.get("peerDependencies", {})),
        "engines":           json.dumps(meta.get("engines", {})),
        "license":           meta.get("license"),
        "funding":           json.dumps(meta.get("funding", {})) if isinstance(meta.get("funding"), (dict, list)) else str(meta.get("funding", "")),
    })

lock_pdf = pd.DataFrame(rows).where(pd.DataFrame(rows).notna(), other=None)
lock_df  = spark.createDataFrame(lock_pdf)

lock_df.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \
    .saveAsTable(f"{TARGET_CATALOG}.{TARGET_SCHEMA}.package_lock")

print(f"package_lock written: {lock_df.count()} row(s)")

# COMMAND ----------

print("Done - both Delta tables updated successfully.")
