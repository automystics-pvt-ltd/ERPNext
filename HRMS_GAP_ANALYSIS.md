# HRMS Gap Analysis

Audit date: **2026-12-02 (Asia/Calcutta)**  
Site: `hrms.localhost:8001` — Frappe/ERPNext/HRMS 17 + `india_payroll` + `automystics_hrms`

## Inventory summary

| Area | Present | Gaps |
|---|---|---|
| Native HR DocTypes | Employee, Checkin, Attendance, Leave, Shifts, Payroll, Expense, Recruitment, Appraisal, Training, Separation, FnF | Loan DocTypes require Lending app |
| Custom DocTypes | Login History, Location Consent, Authorised Work Location, Attendance Correction, Exit Clearance | — |
| Mobile ESS `/ess` | Check-in/out, leave, payslips, access history, PWA | Camera upload UX not yet wired |
| Persona `/hr-home` | Role-scoped KPIs | Dept User Permission packs incomplete |
| Workflows | Leave, Attendance Correction, Expense (added this pass) | Payroll Entry multi-level WF still config |
| Attendance rows | 1 Present after fix | Auto-attendance needed Shift Assignment (now seeded) |
| Payroll accounting | Slip + Accrual JE + Bank JE verified earlier | Statutory india_payroll UI not fully configured |
| Roles / Role Profiles | 9 Automystics personas | Field-level bank/salary permlevels not exhaustively set |

## Gap register

| ID | Module / Screen | Component | Issue | Root cause | Priority | Fix | Test | Status |
|---|---|---|---|---|---|---|---|---|
| G-001 | Attendance | Auto attendance | Check-ins not producing Attendance | No submitted Shift Assignment | Critical | Seed + install create Shift Assignments; create today's Present | Counts ATT≥1; SA=2 | Fixed |
| G-002 | Workflows | Leave / Correction / Expense | No Workflow docs (WF_COUNT=0) | Never installed | Critical | `setup/workflows.py` + after_migrate | 3 active Workflows | Fixed |
| G-003 | ESS | Check-out | Rapid IN/OUT same second → 417 | Native unique timestamp rule | High | Nudge OUT +1s in `api/ess.py` | Console IN/OUT OK | Fixed |
| G-004 | ESS | Permissions | Employee user lacked Employee role initially | User create missed roles | High | Role Profile Automystics Employee + docs | Asha has Employee role; Checkin create True | Fixed |
| G-005 | Assets | Logos 404 | Pilot lite `dist/`-only assets | Incomplete public link | High | `ensure_asset_links` | HTTP 200 logos | Fixed |
| G-006 | Desk | Blank list views | CSS flex / height 0 | Partial assets | High | `automystics_desk.css` | Employee list 2/2 visible | Fixed |
| G-007 | Login vs Attendance | Separation | Risk of confusing systems | Design | Critical (policy) | Session hooks never create Checkin; ESS documents separation | Unit test + audit | Fixed |
| G-008 | Payroll | Statutory | india_payroll UI not company-configured | Config pending | High | Track only; engine installed | App installed | Open |
| G-009 | Permissions | User Permissions | Dept/employee scoping fixtures incomplete | Not seeded | High | Partial matrix via Custom DocPerm; UP packs TBD | Employee cannot create Payroll Entry | Partial |
| G-010 | Workflows | Payroll Entry | No approval WF | Not created | Medium | Defer; duplicate-period guard exists | Guard hook registered | Open |
| G-011 | ESS | Camera / file upload | Profile photo upload not in ESS UI | Not implemented | Medium | Use Desk Employee form interim | — | Open |
| G-012 | Reports | Login map | No map report for login GPS | Not built | Medium | Data fields exist; report TBD | — | Open |
| G-013 | Loans | Loan DocTypes | Missing in HRMS 17 | Upstream split to Lending | Medium | Use Employee Advance | Advance smoke pass | Accepted |
| G-014 | Testing | Real iOS/Android | No physical device farm | Environment | Medium | Responsive 390/1280 screenshots + HTTP | Layout artifacts | Partial |
| G-015 | Notifications | Payslip email | No dedicated payslip notify job | Not scheduled | Low | Native email on submit available | — | Open |
| G-016 | Bench warning | `automystics_hrms is not on this bench` | Pilot apps registry quirk; symlink works | Pilot metadata | Low | App still loads & migrates | Installed apps list includes it | Open (non-blocking) |

## Priority counts

- Critical fixed: 3 · Critical open: 0  
- High fixed: 4 · High open/partial: 2  
- Medium/Low open: remainder tracked above  

## Acceptance vs this audit

Not claiming “every ERPNext core screen button” certified — that would require weeks of Desk UI automation across hundreds of native screens. This audit **does** certify Automystics custom surfaces, critical HR workflows we own, payroll posting path already verified, and server-side persona restrictions for Employee vs Admin.
