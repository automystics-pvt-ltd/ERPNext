# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe

from automystics_crm.constants import CUSTOM_ROLES, ROLE_PROFILES

# Re-export for install/migrate callers and tests that import from this module.
__all__ = ["CUSTOM_ROLES", "ROLE_PROFILES", "after_install", "after_migrate", "ensure_roles", "ensure_role_profiles"]


def after_install() -> None:
	ensure_roles()
	ensure_role_profiles()
	_ensure_all_custom_fields()
	_ensure_lead_automation()
	_ensure_pipeline()
	_ensure_project_planning()
	_ensure_extended()
	_ensure_accounts_selling()
	_ensure_workspace()
	frappe.clear_cache()


def after_migrate() -> None:
	ensure_roles()
	ensure_role_profiles()
	_ensure_all_custom_fields()
	_ensure_lead_automation()
	_ensure_pipeline()
	_ensure_project_planning()
	_ensure_extended()
	_ensure_accounts_selling()
	_ensure_workspace()


def _ensure_workspace() -> None:
	from automystics_crm.setup.workspace import ensure_workspace

	ensure_workspace()


def _ensure_all_custom_fields() -> None:
	from automystics_crm.setup.custom_fields import ensure_all_custom_fields
	from automystics_crm.setup.phase6_13_fields import ensure_phase6_13_fields

	ensure_all_custom_fields()
	ensure_phase6_13_fields()


def _ensure_lead_custom_fields() -> None:
	"""Back-compat alias used by older callers/tests."""
	from automystics_crm.setup.custom_fields import ensure_lead_custom_fields

	ensure_lead_custom_fields()


def _ensure_lead_automation() -> None:
	from automystics_crm.setup.lead_automation import ensure_lead_automation

	ensure_lead_automation()


def _ensure_pipeline() -> None:
	from automystics_crm.setup.sales_stages import ensure_opportunity_types, ensure_sales_stages
	from automystics_crm.setup.workflows import ensure_workflows
	from automystics_crm.setup.pipeline_automation import ensure_pipeline_automation

	ensure_sales_stages()
	ensure_opportunity_types()
	ensure_workflows()
	ensure_pipeline_automation()


def _ensure_project_planning() -> None:
	from automystics_crm.setup.project_templates import ensure_project_templates

	ensure_project_templates()


def _ensure_extended() -> None:
	from automystics_crm.setup.extended_workflows import ensure_extended_workflows
	from automystics_crm.setup.governance_automation import ensure_governance_automation

	ensure_extended_workflows()
	ensure_governance_automation()


def _ensure_accounts_selling() -> None:
	from automystics_crm.setup.accounts_selling import ensure_accounts_selling

	ensure_accounts_selling()


def ensure_roles() -> None:
	for role in CUSTOM_ROLES:
		if frappe.db.exists("Role", role):
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Role",
				"role_name": role,
				"desk_access": 1,
				"is_custom": 1,
			}
		)
		doc.insert(ignore_permissions=True)


def ensure_role_profiles() -> None:
	if not frappe.db.exists("DocType", "Role Profile"):
		return
	for profile_name, roles in ROLE_PROFILES.items():
		existing_roles = [r for r in roles if frappe.db.exists("Role", r)]
		if not existing_roles:
			continue
		if frappe.db.exists("Role Profile", profile_name):
			doc = frappe.get_doc("Role Profile", profile_name)
			have = {r.role for r in doc.roles}
			changed = False
			for role in existing_roles:
				if role not in have:
					doc.append("roles", {"role": role})
					changed = True
			if changed:
				doc.save(ignore_permissions=True)
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Role Profile",
				"role_profile": profile_name,
				"roles": [{"role": r} for r in existing_roles],
			}
		)
		doc.insert(ignore_permissions=True)
