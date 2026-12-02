# CI/CD and Deployment Guide

**Date:** 2026-12-02 (Asia/Calcutta)

## Repositories
- Ops / docs: `automystics-pvt-ltd/ERPNext` (this repo).
- Custom app: `automystics-pvt-ltd/automystics_hrms` (install on bench when ready).
- Images: `frappe/erpnext` Docker tags (pin versions).

## Branching
- `main` — production-aligned docs and deploy metadata.
- Feature branches `cursor/*-6d7e` — PRs for review.
- Staging site (future): separate Frappe site + DB; never overwrite prod.

## Release steps (production)
1. Merge PR; tag release if desired.
2. Snapshot / backup site.
3. Pull compose / custom app on VPS.
4. `bench migrate` → build assets if needed → restart.
5. Smoke tests (login, Company, Employee, Attendance).
6. Record version in BACKEND_PROGRESS.md.

## Tests before promote
- Unit: `automystics_hrms` pytest / `bench run-tests`.
- Permission + company isolation tests.
- Manual Habari / Desk smoke on staging.

## Rollback
Revert git deploy; restore DB+files from pre-release backup; pin prior image digest.

## Forbidden
Blind major version bumps of Frappe/ERPNext without custom-app compatibility check.
