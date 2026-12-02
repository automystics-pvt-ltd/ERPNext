# Automystics HRMS

Custom Frappe app that **extends** Frappe HR (`hrms`) and India Payroll (`india_payroll`) for Automystics. It does **not** fork or reimplement the payroll engine.

## Stack

| App | Role |
|---|---|
| `frappe` 17 | Framework |
| `erpnext` 17 | Company, accounting, assets |
| `hrms` 17 | Employee, attendance, leave, payroll, recruitment, performance, training, exit |
| `india_payroll` | PF, ESI, PT, LWF, TDS / tax regimes |
| `automystics_hrms` | Roles, login audit, location consent + geofence, attendance corrections, exit clearance, duplicate payroll guard |

## Branding & public assets

- Logo: `/assets/automystics_hrms/images/automystics-logo.svg`
- Favicon: `/assets/automystics_hrms/images/automystics-favicon.svg`
- Wordmark: `/assets/automystics_hrms/images/automystics-wordmark.svg`
- Desk support CSS/JS: `public/css/automystics_desk.css`, `public/js/automystics_desk.js`

`after_install` / `after_migrate` call `automystics_hrms.setup.assets.ensure_asset_links` so Pilot lite installs that only unpack `dist/` still expose images and other public files under `/assets/<app>/…`.

## Install (Pilot)

```bash
# app sources live in this repository
ln -sfn /path/to/ERPNext/automystics_hrms /path/to/bench/apps/automystics_hrms
pilot -b <bench> get-app /path/to/ERPNext/automystics_hrms --skip-assets --install-dependencies
pilot -b <bench> install-app <site> automystics_hrms
```

Seed demo org data (Administrator / HR Admin):

```bash
pilot -b <bench> frappe --site <site> execute automystics_hrms.setup.seed.run
```

## Custom DocTypes

- **Employee Login History** — login/logout audit trail
- **Employee Location Consent** — explicit consent before geofenced check-in
- **Authorised Work Location** — company geofences
- **Attendance Correction Request** — missing/wrong punch approvals → Employee Checkin
- **Exit Clearance Checklist** — departmental clearance before FnF

## Documentation

See repository root: `HRMS_ARCHITECTURE.md`, `HRMS_REQUIREMENTS.md`, `HRMS_PROGRESS.md`, `HRMS_TEST_CASES.md`, `HRMS_KNOWN_ISSUES.md`.
