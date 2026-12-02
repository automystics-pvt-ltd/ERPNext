# Database Performance Guide

**Date:** 2026-12-02 (Asia/Calcutta)

## Current baseline (erp360 Docker MariaDB)
- `innodb_buffer_pool_size` = **128MB** → raise after setting container memory limits.
- `max_connections` = 151.
- No slow query log enabled yet.

## Recommended Stage-1 tuning (single 15 GB VPS)
Example direction (validate under load):
- Container memory reservation for `db`: 4–6 GB.
- `innodb_buffer_pool_size` ≈ 3–4G.
- Keep `innodb_log_file_size` / flush defaults until measured.
- Enable `slow_query_log` with `long_query_time=1` (or 2).

## Application patterns
- Paginate list APIs (`limit_page_length`).
- Avoid queries in Python loops (batch `get_all`).
- Prefer indexed filters: `company`, `employee`, `posting_date`, `docstatus`.
- Do not add duplicate indexes blindly — check `SHOW INDEX`.

## Monitoring
- Weekly: top slow queries, table sizes for Checkin/Slip/Error Log.
- Alert: disk > 80%, connections > 80% of max, buffer pool hit rate if available.

## What not to do yet
- Partitioning, sharding, read replicas — wait for Stage 3–4 metrics.
