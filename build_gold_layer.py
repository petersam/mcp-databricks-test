# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE cyber_prod.gold.package_dependency_report AS
# MAGIC SELECT
# MAGIC   project_name,
# MAGIC   project_version,
# MAGIC   project_description,
# MAGIC   COUNT(*)                                                            AS total_packages,
# MAGIC   SUM(CASE WHEN is_direct_dependency THEN 1 ELSE 0 END)              AS direct_dependencies,
# MAGIC   SUM(CASE WHEN NOT is_direct_dependency THEN 1 ELSE 0 END)          AS transitive_dependencies,
# MAGIC   SUM(CASE WHEN is_dev THEN 1 ELSE 0 END)                            AS dev_packages,
# MAGIC   SUM(CASE WHEN NOT is_dev THEN 1 ELSE 0 END)                        AS prod_packages,
# MAGIC   COUNT(DISTINCT license)                                             AS unique_license_count,
# MAGIC   array_join(array_sort(collect_set(
# MAGIC     CASE WHEN license IS NOT NULL AND license != '' THEN license END
# MAGIC   )), ', ')                                                           AS licenses_used,
# MAGIC   SUM(CASE WHEN license IS NULL OR license = '' THEN 1 ELSE 0 END)   AS packages_without_license,
# MAGIC   SUM(CASE WHEN is_peer     THEN 1 ELSE 0 END)                       AS peer_packages,
# MAGIC   SUM(CASE WHEN is_optional THEN 1 ELSE 0 END)                       AS optional_packages,
# MAGIC   current_timestamp()                                                 AS processed_at
# MAGIC FROM cyber_prod.silver.package_dependencies
# MAGIC GROUP BY project_name, project_version, project_description
