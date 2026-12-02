# Backend Test Results

**Date:** 2026-12-02 (Asia/Calcutta)

## Executed this audit cycle
| Test | Result | Notes |
|---|---|---|
| Live site HTTPS `/login` | Pass | erp360.automystics.tech |
| Docker `ps` healthy services | Pass | backend/frontend/db/redis/queues |
| Version probe (bench version) | Pass | Frappe/ERPNext/HRMS 16.x |
| HRMS assets `/assets/hrms/...` | Pass | after ensure-hrms fix |
| Password reset email (System Manager) | Pass | Gmail delivery verified |
| Administrator email reset | N/A | Framework skips by design |
| Custom app installed on prod | Fail / not done | App in git only; pyproject pins ≥17 vs prod 16.x |
| Custom app unit tests on erp360 | Not run | ~18 IntegrationTestCase methods; need matching bench |
| Habari Company created | Fail / incomplete | 0 Company |
| innodb_buffer_pool ≥ 1G | Fail | still 128MB default |
| Off-server backup automation | Fail / not done | Phase 7 |
| 100 concurrent user load | Not run | Blocked until baseline + staging |

## Next runs
Document date, tool (k6/locust), p95 latency, error rate, CPU/RAM in this file after each campaign.
