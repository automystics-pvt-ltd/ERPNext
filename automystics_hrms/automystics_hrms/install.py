# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe


CUSTOM_ROLES = [
	"Super Admin",
	"HR Admin",
	"HR Executive",
	"Payroll Admin",
	"Finance Manager",
	"Department Manager",
	"Reporting Manager",
]


def after_install() -> None:
	ensure_roles()
	ensure_role_permissions()
	ensure_role_profiles()
	ensure_checkin_custom_fields()
	_ensure_workflows()
	_ensure_enterprise()
	_ensure_workspace()
	_ensure_branding_and_assets()
	frappe.clear_cache()


def after_migrate() -> None:
	ensure_roles()
	ensure_role_permissions()
	ensure_role_profiles()
	ensure_checkin_custom_fields()
	_ensure_workflows()
	_ensure_enterprise()
	_ensure_workspace()
	_ensure_branding_and_assets()


def _ensure_enterprise() -> None:
	from automystics_hrms.setup.enterprise import ensure_enterprise_foundations

	ensure_enterprise_foundations()


def _ensure_workspace() -> None:
	from automystics_hrms.setup.workspace import ensure_workspace

	ensure_workspace()


def _ensure_workflows() -> None:
	from automystics_hrms.setup.workflows import ensure_workflows

	ensure_workflows()


def _ensure_branding_and_assets() -> None:
	from automystics_hrms.setup.assets import ensure_asset_links, ensure_website_branding

	ensure_asset_links()
	ensure_website_branding()


ROLE_PROFILES = {
	"Automystics Super Admin": ["System Manager", "Super Admin", "HR Admin", "Payroll Admin"],
	"Automystics HR Admin": ["HR Admin", "HR Manager", "HR User", "Employee"],
	"Automystics HR Manager": ["HR Manager", "HR User", "Employee"],
	"Automystics HR Executive": ["HR Executive", "HR User", "Employee"],
	"Automystics Payroll Admin": ["Payroll Admin", "Employee"],
	"Automystics Finance Manager": ["Finance Manager", "Accounts Manager", "Employee"],
	"Automystics Department Manager": ["Department Manager", "Employee"],
	"Automystics Reporting Manager": ["Reporting Manager", "Employee"],
	"Automystics Employee": ["Employee"],
}


def ensure_role_profiles() -> None:
	"""Create Role Profiles for each persona (idempotent)."""
	if not frappe.db.exists("DocType", "Role Profile"):
		return
	for profile_name, roles in ROLE_PROFILES.items():
		if frappe.db.exists("Role Profile", profile_name):
			doc = frappe.get_doc("Role Profile", profile_name)
		else:
			doc = frappe.get_doc({"doctype": "Role Profile", "role_profile": profile_name})
		existing = {r.role for r in doc.get("roles") or []}
		for role in roles:
			if role not in existing and frappe.db.exists("Role", role):
				doc.append("roles", {"role": role})
		if doc.is_new():
			doc.insert(ignore_permissions=True)
		else:
			doc.save(ignore_permissions=True)


def ensure_checkin_custom_fields() -> None:
	"""Extend Employee Checkin with device/source/address without editing core JSON."""
	fields = [
		{
			"fieldname": "attendance_source",
			"label": "Attendance Source",
			"fieldtype": "Select",
			"options": "\nESS Portal\nDesk\nMobile App\nBiometric\nCorrection\nOther",
			"insert_after": "device_id",
		},
		{
			"fieldname": "device_type",
			"label": "Device Type",
			"fieldtype": "Select",
			"options": "\nDesktop\nMobile\nTablet\nOther",
			"insert_after": "attendance_source",
		},
		{
			"fieldname": "browser",
			"label": "Browser",
			"fieldtype": "Data",
			"insert_after": "device_type",
		},
		{
			"fieldname": "location_address",
			"label": "Location Address",
			"fieldtype": "Small Text",
			"insert_after": "longitude",
		},
	]
	for spec in fields:
		name = f"Employee Checkin-{spec['fieldname']}"
		if frappe.db.exists("Custom Field", name):
			continue
		frappe.get_doc(
			{
				"doctype": "Custom Field",
				"dt": "Employee Checkin",
				**spec,
			}
		).insert(ignore_permissions=True)


def ensure_roles() -> None:
	for role in CUSTOM_ROLES:
		if frappe.db.exists("Role", role):
			continue
		frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(
			ignore_permissions=True
		)


def ensure_role_permissions() -> None:
	"""Grant Automystics roles access to native + custom HR DocTypes."""
	full = {"read": 1, "write": 1, "create": 1, "delete": 1, "submit": 1, "cancel": 1, "report": 1, "export": 1, "print": 1, "email": 1}
	manage = {"read": 1, "write": 1, "create": 1, "submit": 1, "report": 1, "export": 1, "print": 1, "email": 1}
	approve = {"read": 1, "write": 1, "submit": 1, "report": 1, "print": 1, "email": 1}
	employee = {"read": 1, "write": 1, "create": 1, "report": 1, "print": 1}

	matrix: dict[str, dict[str, dict]] = {
		"HR Admin": {
			"Employee": full,
			"Attendance": full,
			"Employee Checkin": full,
			"Leave Application": full,
			"Leave Allocation": full,
			"Salary Structure": full,
			"Salary Slip": full,
			"Payroll Entry": full,
			"Expense Claim": full,
			"Employee Advance": full,
			"Job Opening": full,
			"Appraisal": full,
			"Training Program": full,
			"Employee Separation": full,
			"Full and Final Statement": full,
			"Employee Login History": {"read": 1, "report": 1, "export": 1, "print": 1},
			"Employee Location Consent": full,
			"Authorised Work Location": full,
			"Attendance Correction Request": full,
			"Exit Clearance Checklist": full,
			"Company Policy": full,
			"Policy Acknowledgement": full,
			"Approval Delegation": full,
			"HR Integration Registry": full,
			"Data Retention Policy": full,
		},
		"HR Executive": {
			"Employee": manage,
			"Attendance": manage,
			"Employee Checkin": manage,
			"Leave Application": manage,
			"Leave Allocation": manage,
			"Expense Claim": manage,
			"Job Opening": manage,
			"Job Applicant": manage,
			"Attendance Correction Request": manage,
			"Employee Login History": {"read": 1, "report": 1, "print": 1},
			"Company Policy": {"read": 1, "report": 1, "print": 1},
			"Policy Acknowledgement": manage,
		},
		"Payroll Admin": {
			"Salary Structure": full,
			"Salary Structure Assignment": full,
			"Salary Slip": full,
			"Payroll Entry": full,
			"Additional Salary": full,
			"Employee Advance": manage,
			"Full and Final Statement": full,
			"Gratuity": full,
			"HR Integration Registry": {"read": 1, "report": 1, "export": 1},
		},
		"Finance Manager": {
			"Salary Slip": approve,
			"Payroll Entry": approve,
			"Expense Claim": approve,
			"Employee Advance": approve,
			"Journal Entry": approve,
			"Payment Entry": approve,
		},
		"Department Manager": {
			"Attendance": approve,
			"Leave Application": approve,
			"Expense Claim": approve,
			"Attendance Correction Request": approve,
			"Appraisal": manage,
			"Approval Delegation": employee,
		},
		"Reporting Manager": {
			"Attendance": approve,
			"Leave Application": approve,
			"Expense Claim": approve,
			"Attendance Correction Request": approve,
			"Approval Delegation": employee,
		},
		"Employee": {
			"Employee": {"read": 1, "write": 1, "print": 1},
			"Employee Checkin": employee,
			"Attendance": {"read": 1, "report": 1, "print": 1},
			"Leave Application": employee,
			"Salary Slip": {"read": 1, "print": 1, "email": 1},
			"Expense Claim": employee,
			"Employee Advance": {"read": 1, "create": 1, "write": 1, "print": 1},
			"Employee Login History": {"read": 1, "print": 1},
			"Employee Location Consent": employee,
			"Attendance Correction Request": employee,
			"Exit Clearance Checklist": {"read": 1, "print": 1},
			"Authorised Work Location": {"read": 1},
			"Company Policy": {"read": 1, "print": 1},
			"Policy Acknowledgement": employee,
			"Approval Delegation": employee,
		},
		"Super Admin": {
			"Employee": full,
			"Payroll Entry": full,
			"Salary Slip": full,
			"Employee Login History": full,
			"HR Integration Registry": full,
			"Data Retention Policy": full,
		},
	}

	for role, doctypes in matrix.items():
		for doctype, perms in doctypes.items():
			if not frappe.db.exists("DocType", doctype):
				continue
			_ensure_custom_perm(doctype, role, perms)


def _ensure_custom_perm(doctype: str, role: str, perms: dict, *, force_update: bool = False) -> None:
	"""Insert or optionally update Custom DocPerm for Automystics roles.

	Default remains insert-only when a DocPerm/Custom DocPerm already exists, so
	operator customizations are preserved. Pass force_update=True (or set site
	config automystics_force_perm_sync=1) to re-apply the matrix values.
	"""
	force_update = force_update or bool(frappe.conf.get("automystics_force_perm_sync"))
	if frappe.db.exists("DocPerm", {"parent": doctype, "role": role, "permlevel": 0}):
		return

	fields = {
		"read": perms.get("read", 0),
		"write": perms.get("write", 0),
		"create": perms.get("create", 0),
		"delete": perms.get("delete", 0),
		"submit": perms.get("submit", 0),
		"cancel": perms.get("cancel", 0),
		"amend": perms.get("amend", 0),
		"report": perms.get("report", 0),
		"export": perms.get("export", 0),
		"import": perms.get("import", 0),
		"share": perms.get("share", 0),
		"print": perms.get("print", 0),
		"email": perms.get("email", 0),
	}

	existing = frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0})
	if existing:
		if not force_update:
			return
		doc = frappe.get_doc("Custom DocPerm", existing)
		changed = False
		for key, value in fields.items():
			if doc.get(key) != value:
				doc.set(key, value)
				changed = True
		if changed:
			doc.save(ignore_permissions=True)
		return

	doc = frappe.get_doc(
		{
			"doctype": "Custom DocPerm",
			"parent": doctype,
			"parenttype": "DocType",
			"parentfield": "permissions",
			"role": role,
			"permlevel": 0,
			**fields,
		}
	)
	doc.insert(ignore_permissions=True)
