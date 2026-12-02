# Security Architecture

**Date:** 2026-12-02 (Asia/Calcutta)

## Authentication
- Frappe session auth; HTTPS only on erp360.
- Password reset: Email Account required; **Administrator cannot reset via email** (framework).
- Policy: System Managers use strong passwords; enable 2FA when available for admins.
- Login rate limits / lockout via framework settings.

## Authorization
- Roles + Role Profiles (Automystics personas in custom app).
- Company / Employee User Permissions after seed.
- Salary/bank fields: restrict to Payroll/Finance/HR Admin (permlevels).
- Every whitelist re-checks server-side.

## Data protection
- TLS at CloudPanel NGINX.
- Private files under `sites/.../private/files`.
- Secrets in VPS files / env — not git.
- **Immediate:** ensure host MariaDB is not world-reachable on `:3306`.

## Privacy
- GPS only with `Employee Location Consent`.
- Login history ≠ attendance.
- Retention via `Data Retention Policy` + daily job (custom app).

## Audit
- DocTypes Version/Activity where enabled.
- Custom login history.
- Error Log without secrets/PII in messages.

## Testing
- Permission tests in custom app test modules.
- Attach private file as Employee vs HR Admin.
- Cross-company document access must fail.
