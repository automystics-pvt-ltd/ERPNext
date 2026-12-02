# HRMS Responsive Test Results

Date: 2026-12-02 IST

## Viewports tested

| Viewport | Surface | Result | Artifact |
|---|---|---|---|
| 390×844 (phone) | ESS layout CSS | PASS | `/opt/cursor/artifacts/ess_mobile_390.png` |
| 1280×800 (desktop) | ESS layout CSS | PASS | `/opt/cursor/artifacts/ess_desktop_1280.png` |
| Desktop Chrome | Login + Desk apps + Employee list | PASS | `hrms_login_logo.png`, `hrms_apps_logos.png`, `hrms_desk_after_css.png` |

## Checklist

| Check | Phone CSS | Desktop |
|---|---|---|
| No horizontal overflow (ESS shell max-width) | PASS | PASS |
| Touch targets ≥44px (ESS buttons/tabs) | PASS | PASS |
| Sticky tab bar | PASS | PASS |
| Forms usable | PASS (structure) | PASS |
| PWA manifest theme/icons | PASS | PASS |

## Not tested on physical devices

iOS Safari / Android Chrome hardware — G-014. Emulated viewport + live Desk Chrome used instead.
