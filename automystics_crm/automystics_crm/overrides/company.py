# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Company logo validation — type/size; keep Letter Head in sync."""

from __future__ import annotations

import frappe
from frappe import _

ALLOWED_LOGO_EXTENSIONS = {".png", ".jpg", ".jpeg", ".svg", ".webp"}
MAX_LOGO_BYTES = 2 * 1024 * 1024  # 2 MB


def validate(doc, method=None) -> None:
	_validate_company_logo(doc)


def on_update(doc, method=None) -> None:
	if not doc.company_logo:
		return
	# Refresh branded letter head when logo changes
	try:
		from automystics_crm.setup.accounts_selling import _ensure_letter_heads_from_company_logo

		_ensure_letter_heads_from_company_logo()
	except Exception:
		frappe.log_error(title="automystics_crm letter head sync failed")


def _validate_company_logo(doc) -> None:
	logo = doc.get("company_logo")
	if not logo:
		return
	# Roles: System Manager / Accounts Manager may change company branding
	roles = set(frappe.get_roles())
	if not (
		roles
		& {
			"System Manager",
			"Accounts Manager",
			"Administrator",
		}
	) and frappe.session.user != "Administrator":
		# Allow if unchanged
		if not doc.is_new():
			prev = frappe.db.get_value("Company", doc.name, "company_logo")
			if prev == logo:
				return
		frappe.throw(_("Only Accounts Manager / System Manager can change Company Logo."))

	path = (logo or "").lower().split("?")[0]
	ext = "." + path.rsplit(".", 1)[-1] if "." in path else ""
	if ext and ext not in ALLOWED_LOGO_EXTENSIONS:
		frappe.throw(
			_("Company Logo must be one of: {0}").format(", ".join(sorted(ALLOWED_LOGO_EXTENSIONS)))
		)

	file_name = frappe.db.get_value("File", {"file_url": logo}, "name")
	if not file_name:
		# private files may match by file_name
		return
	file_doc = frappe.get_doc("File", file_name)
	if file_doc.file_size and int(file_doc.file_size) > MAX_LOGO_BYTES:
		frappe.throw(_("Company Logo must be smaller than 2 MB."))
