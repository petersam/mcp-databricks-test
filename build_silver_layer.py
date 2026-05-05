# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE cyber_prod.silver.package_dependencies AS
# MAGIC WITH project AS (
# MAGIC   SELECT
# MAGIC     name                                                    AS project_name,
# MAGIC     version                                                 AS project_version,
# MAGIC     description                                             AS project_description,
# MAGIC     from_json(dependencies, 'map<string,string>')           AS declared_deps
# MAGIC   FROM cyber_prod.raw.package_json
# MAGIC ),
# MAGIC resolved AS (
# MAGIC   SELECT
# MAGIC     regexp_replace(package_path, '^node_modules/', '')      AS package_name,
# MAGIC     version                                                 AS resolved_version,
# MAGIC     resolved                                                AS registry_url,
# MAGIC     integrity,
# MAGIC     (dev      = 'True')                                     AS is_dev,
# MAGIC     (peer     = 'True')                                     AS is_peer,
# MAGIC     (optional = 'True')                                     AS is_optional,
# MAGIC     license,
# MAGIC     engines,
# MAGIC     dependencies                                            AS sub_dependencies
# MAGIC   FROM cyber_prod.raw.package_lock
# MAGIC   WHERE package_path != '(root)'
# MAGIC )
# MAGIC SELECT
# MAGIC   p.project_name,
# MAGIC   p.project_version,
# MAGIC   p.project_description,
# MAGIC   r.package_name,
# MAGIC   p.declared_deps[r.package_name]                          AS declared_version_range,
# MAGIC   r.resolved_version,
# MAGIC   r.registry_url,
# MAGIC   r.integrity,
# MAGIC   r.license,
# MAGIC   r.is_dev,
# MAGIC   r.is_peer,
# MAGIC   r.is_optional,
# MAGIC   r.engines,
# MAGIC   (p.declared_deps[r.package_name] IS NOT NULL)            AS is_direct_dependency,
# MAGIC   current_timestamp()                                      AS processed_at
# MAGIC FROM resolved r
# MAGIC CROSS JOIN project p
