# HRMS Integration Status

Registry DocType: **HR Integration Registry** (custom). Credentials are never committed to git.

| Integration | Type | Status | Credentials / licence | Notes |
|---|---|---|---|---|
| Frappe Email Queue | Email | Not Configured | SMTP in Email Account | Required for payslip email + digests |
| ERPNext Accounting | Accounting | Healthy | None | Accrual + bank JEs verified |
| Biometric Device Import | Biometric | Not Configured | Vendor API/licence | Use Checkin `attendance_source=Biometric` + Attendance Tool/CSV |
| Bank Payment Export | Banking | Not Configured | Bank mandate + SFTP | Organisation-specific formats |
| Document Storage | Document Storage | Configured | Optional S3 in site_config | Native File/Attach |

## Other configured services

| Service | Status |
|---|---|
| MariaDB | Running |
| Redis cache/queue | Ports 13001/11001 |
| india_payroll | Installed; Payroll Settings statute toggles seeded; establishment codes blank |
| Web `/ess` `/hr-home` Desk | Port 8001 |

## External blockers (documented, not simulated)

- SMTP credentials  
- Biometric vendor licence  
- Bank payment channel credentials  
- Optional cloud object storage keys  
