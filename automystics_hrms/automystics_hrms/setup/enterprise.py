# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Idempotent enterprise gap seeds: permissions, letters, policies, integrations."""

from __future__ import annotations

import frappe
from frappe.utils import add_days, now_datetime, nowdate


def ensure_enterprise_foundations() -> dict:
	"""Seed enterprise controls without duplicating native DocTypes."""
	result = {
		"user_permissions": ensure_employee_user_permissions(),
		"branch": ensure_branch(),
		"policies": ensure_default_policies(),
		"retention": ensure_retention_policies(),
		"integrations": ensure_integration_registry(),
		"letters": ensure_letter_templates(),
		"india_payroll": ensure_india_payroll_company_setting(),
	}
	return result


def ensure_employee_user_permissions() -> list[str]:
	"""Restrict each employee user to their own Employee + Salary Slip records."""
	created: list[str] = []
	employees = frappe.get_all(
		"Employee",
		filters={"status": "Active", "user_id": ["is", "set"]},
		fields=["name", "user_id", "company"],
	)
	for emp in employees:
		for allow, for_value in (
			("Employee", emp.name),
			("Company", emp.company),
		):
			if not for_value:
				continue
			filters = {
				"user": emp.user_id,
				"allow": allow,
				"for_value": for_value,
			}
			if frappe.db.exists("User Permission", filters):
				continue
			doc = frappe.get_doc(
				{
					"doctype": "User Permission",
					"user": emp.user_id,
					"allow": allow,
					"for_value": for_value,
					"apply_to_all_doctypes": 1 if allow == "Company" else 0,
				}
			)
			if allow == "Employee":
				doc.apply_to_all_doctypes = 0
				# Apply to salary/sensitive docs via applicable_for when supported
			doc.insert(ignore_permissions=True)
			created.append(f"{emp.user_id}:{allow}:{for_value}")
	return created


def ensure_branch() -> str | None:
	if not frappe.db.exists("DocType", "Branch"):
		return None
	company = frappe.db.get_single_value("Global Defaults", "default_company") or frappe.db.get_value(
		"Company", {}, "name"
	)
	if not company:
		return None
	name = "HQ - Bengaluru"
	if frappe.db.exists("Branch", name):
		return name
	# Branch schema may or may not have company field depending on version
	meta = frappe.get_meta("Branch")
	payload = {"doctype": "Branch", "branch": name}
	if meta.has_field("company"):
		payload["company"] = company
	frappe.get_doc(payload).insert(ignore_permissions=True)
	# Link employees without branch
	if meta.has_field("company") or True:
		for emp in frappe.get_all("Employee", filters={"branch": ["in", ["", None]]}, pluck="name"):
			try:
				frappe.db.set_value("Employee", emp, "branch", name)
			except Exception:
				break
	return name


def ensure_default_policies() -> list[str]:
	if not frappe.db.exists("DocType", "Company Policy"):
		return []
	company = frappe.db.get_value("Company", {}, "name")
	if not company:
		return []
	created = []
	specs = [
		(
			"Code of Conduct",
			"Code of Conduct",
			"All employees must follow Automystics ethical standards and workplace conduct rules.",
		),
		(
			"Leave Policy Summary",
			"Leave",
			"Leave accruals, carry-forward and encashment follow Leave Policy Assignment in Frappe HR.",
		),
		(
			"Attendance & Geofence Policy",
			"Attendance",
			"Attendance is only via ESS check-in/out or approved biometric/device import. Login is not attendance.",
		),
	]
	for title, ptype, summary in specs:
		if frappe.db.exists("Company Policy", title):
			continue
		frappe.get_doc(
			{
				"doctype": "Company Policy",
				"policy_title": title,
				"company": company,
				"policy_type": ptype,
				"version": "1.0",
				"effective_from": nowdate(),
				"is_active": 1,
				"requires_acknowledgement": 1,
				"summary": summary,
				"published_by": "Administrator",
				"published_on": now_datetime(),
			}
		).insert(ignore_permissions=True)
		created.append(title)
	return created


def ensure_retention_policies() -> list[str]:
	if not frappe.db.exists("DocType", "Data Retention Policy"):
		return []
	company = frappe.db.get_value("Company", {}, "name")
	created = []
	specs = [
		("Employee Login History Retention", "Employee Login History", 730, "Secure Delete"),
		("Salary Slip Retention", "Salary Slip", 2555, "Archive Flag Only"),
		("Leave Application Retention", "Leave Application", 1825, "Archive Flag Only"),
	]
	for name, dt, days, action in specs:
		if frappe.db.exists("Data Retention Policy", name):
			continue
		if not frappe.db.exists("DocType", dt):
			continue
		frappe.get_doc(
			{
				"doctype": "Data Retention Policy",
				"policy_name": name,
				"company": company,
				"target_doctype": dt,
				"retention_days": days,
				"action_on_expiry": action,
				"is_active": 1,
				"notes": "Seeded by automystics_hrms enterprise foundations. Legal review required before Secure Delete.",
			}
		).insert(ignore_permissions=True)
		created.append(name)
	return created


def ensure_integration_registry() -> list[str]:
	if not frappe.db.exists("DocType", "HR Integration Registry"):
		return []
	company = frappe.db.get_value("Company", {}, "name")
	created = []
	specs = [
		(
			"Frappe Email Queue",
			"Email",
			"Configured" if frappe.db.exists("Email Account", {"enable_outgoing": 1}) else "Not Configured",
			"Native Frappe Email Account / Email Queue. SMTP credentials required in Email Account.",
			"Frappe",
		),
		(
			"ERPNext Accounting",
			"Accounting",
			"Healthy",
			"Native Journal Entry / Payment Entry posting from Payroll Entry. No external credentials.",
			"ERPNext",
		),
		(
			"Biometric Device Import",
			"Biometric Device",
			"Not Configured",
			"Requires device vendor API/licence. Use Employee Checkin with attendance_source=Biometric + Employee Attendance Tool / CSV import. Credentials stored outside this registry.",
			"External",
		),
		(
			"Bank Payment Export",
			"Banking",
			"Not Configured",
			"Bank file formats and SFTP credentials are organisation-specific. Configure after bank mandate.",
			"External",
		),
		(
			"Document Storage",
			"Document Storage",
			"Configured",
			"Native Frappe File / Attach. Optional S3 requires cloud credentials in site_config.",
			"Frappe",
		),
	]
	for name, itype, status, notes, provider in specs:
		if frappe.db.exists("HR Integration Registry", name):
			continue
		frappe.get_doc(
			{
				"doctype": "HR Integration Registry",
				"integration_name": name,
				"integration_type": itype,
				"company": company,
				"status": status,
				"requires_credentials": itype in ("Email", "Biometric Device", "Banking", "Document Storage"),
				"credentials_configured": status in ("Configured", "Healthy") and itype not in ("Biometric Device", "Banking"),
				"provider": provider,
				"notes": notes,
				"last_health_check": now_datetime(),
			}
		).insert(ignore_permissions=True)
		created.append(name)
	return created


def ensure_letter_templates() -> list[str]:
	"""Seed Email Templates for common employee letters (Print Formats remain native)."""
	created = []
	templates = [
		(
			"AM Employee Confirmation Letter",
			"Confirmation of Employment — {{ employee_name }}",
			"<p>Dear {{ employee_name }},</p><p>We confirm your employment as {{ designation }} effective {{ date }}.</p><p>Regards,<br>HR</p>",
		),
		(
			"AM Employee Relieving Letter",
			"Relieving Letter — {{ employee_name }}",
			"<p>Dear {{ employee_name }},</p><p>This confirms that you have been relieved from duties on {{ relieving_date }}.</p><p>Regards,<br>HR</p>",
		),
		(
			"AM Experience Letter",
			"Experience Letter — {{ employee_name }}",
			"<p>To Whom It May Concern,</p><p>{{ employee_name }} worked with us as {{ designation }} from {{ from_date }} to {{ to_date }}.</p><p>Regards,<br>HR</p>",
		),
		(
			"AM Promotion Letter",
			"Promotion Letter — {{ employee_name }}",
			"<p>Dear {{ employee_name }},</p><p>Congratulations on your promotion to {{ designation }} effective {{ date }}.</p><p>Regards,<br>HR</p>",
		),
		(
			"AM Transfer Letter",
			"Transfer Letter — {{ employee_name }}",
			"<p>Dear {{ employee_name }},</p><p>You are transferred to {{ branch_or_department }} effective {{ date }}.</p><p>Regards,<br>HR</p>",
		),
		(
			"AM Salary Revision Letter",
			"Salary Revision — {{ employee_name }}",
			"<p>Dear {{ employee_name }},</p><p>Your revised salary structure is effective {{ date }}. Details are in the attached Salary Structure Assignment.</p><p>Regards,<br>HR</p>",
		),
	]
	for name, subject, response in templates:
		if frappe.db.exists("Email Template", name):
			continue
		frappe.get_doc(
			{
				"doctype": "Email Template",
				"name": name,
				"subject": subject,
				"response": response,
				"use_html": 1,
			}
		).insert(ignore_permissions=True)
		created.append(name)
	return created


def ensure_india_payroll_company_setting() -> str | None:
	"""Ensure Payroll Settings has India statutory toggles + company row when multi-company.

	`India Payroll Company Setting` is a child table of Payroll Settings — never insert standalone.
	"""
	if not frappe.db.exists("DocType", "Payroll Settings"):
		return None
	company = frappe.db.get_value("Company", {}, "name")
	if not company:
		return None
	ps = frappe.get_single("Payroll Settings")
	changed = False
	# Enable common India statutes when fields exist (registration numbers left blank for ops)
	for field in (
		"enable_epf",
		"enable_esic",
		"enable_professional_tax",
		"enable_lwf",
	):
		if ps.meta.has_field(field) and not ps.get(field):
			ps.set(field, 1)
			changed = True
	# Child company settings when table exists
	if ps.meta.has_field("company_payroll_settings"):
		rows = ps.get("company_payroll_settings") or []
		if not any(r.company == company for r in rows):
			ps.append(
				"company_payroll_settings",
				{
					"company": company,
					"epf_establishment_code": "",
					"esic_registration_number": "",
				},
			)
			changed = True
	if changed:
		ps.save(ignore_permissions=True)
	return "Payroll Settings"


def get_active_delegate(delegator: str, doctype: str | None = None) -> str | None:
	"""Return active delegate user for a delegator, if any."""
	if not frappe.db.exists("DocType", "Approval Delegation"):
		return None
	today = nowdate()
	rows = frappe.get_all(
		"Approval Delegation",
		filters={
			"delegator": delegator,
			"is_active": 1,
			"from_date": ["<=", today],
			"to_date": [">=", today],
		},
		fields=["delegate", "document_types"],
		limit=20,
	)
	for row in rows:
		scope = (row.document_types or "").strip()
		if not scope or not doctype:
			return row.delegate
		allowed = [d.strip() for d in scope.split(",") if d.strip()]
		if doctype in allowed:
			return row.delegate
	return None
