# HRMS Progress Log

## Completed foundation (Phases 0–5)

- Pilot `hrms.localhost:8001` — Frappe/ERPNext/HRMS 17 + india_payroll + `automystics_hrms`
- Custom DocTypes: Login History, Location Consent, Authorised Work Location, Attendance Correction, Exit Clearance
- Payroll verified: slip ₹42,000 / ₹38,400 → accrual JE → bank JE
- Branding logos + asset relink (KI-004/010)

## Phase 6+ — Desktop + Mobile ESS & Personas (2026-12-02 IST)

- [x] Mobile-first ESS portal `/ess` (tabs: Home, Attendance, Leave, Payslips, Access)
- [x] PWA manifest + service worker under `public/ess/`
- [x] Persona dashboard `/hr-home` via `api.persona.get_dashboard`
- [x] Role Profiles for all 9 Automystics personas
- [x] ESS APIs: get_context, check_in_out, apply_leave, list_attendance, login history, login GPS, corrections
- [x] Employee Checkin Custom Fields: attendance_source, device_type, browser, location_address
- [x] Login History fields: device_type, browser, session_duration_minutes
- [x] Schedulers: leave expiry, missing checkout (>12h), employee document expiry dates
- [x] Verified as `asha.verma@automystics.com` (Employee): ESS/HR-Home HTTP 200; IN/OUT check-ins with geofence; persona KPIs; Admin Super Admin dashboard

### Evidence

- ESS assets HTTP 200; mobile 390px + desktop 1280 layout shots
- Check-ins `EMP-CKIN-12-2026-000005/000006`
- Payslip KPI ₹38,400 on Employee persona dashboard

## Gap analysis pass (2026-12-02 IST)

- [x] Application inventory + gap register (`HRMS_GAP_ANALYSIS.md`)
- [x] Screen / functional / workflow / permission / responsive docs
- [x] Fixed G-001 Shift Assignments + Attendance Present
- [x] Fixed G-002 Leave / Correction / Expense workflows (`setup/workflows.py`)
- [x] Fixed G-003 ESS OUT same-second timestamp nudge
- [x] Automated gap test module `tests/test_gap_validation.py`
- [ ] G-008 india_payroll statutory UI configuration
- [ ] G-009 full User Permission packs + salary field permlevels
- [ ] G-010 Payroll Entry approval workflow
- [ ] G-011 ESS camera/profile upload
- [ ] G-014 physical iOS/Android device farm

## Remaining

- User Permission packs for dept isolation + field permlevels
- india_payroll statutory masters UI configuration
- Payroll Entry approval workflow
- Broader multi-device GUI video (iOS/Android real devices)
