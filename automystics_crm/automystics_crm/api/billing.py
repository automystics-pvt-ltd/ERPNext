# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Billing helpers — draft Sales Invoice from Project/SO (no invented GL)."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import flt, nowdate


@frappe.whitelist()
def create_project_invoice_draft(
	project: str,
	sales_order: str | None = None,
	amount: float | None = None,
	item_code: str | None = None,
) -> dict:
	"""Create a Draft Sales Invoice linked to Project (and SO when provided).

	Amounts must come from caller (milestone/T&M) — never invents line totals.
	"""
	_require_finance_role()
	if not project or not frappe.db.exists("Project", project):
		frappe.throw(_("Valid project is required"))

	proj = frappe.get_doc("Project", project)
	so_name = sales_order or proj.sales_order
	if not so_name:
		frappe.throw(_("Project has no Sales Order; pass sales_order explicitly."))

	so = frappe.get_doc("Sales Order", so_name)
	if so.docstatus != 1:
		frappe.throw(_("Sales Order must be submitted"))

	if amount is None:
		frappe.throw(_("amount is required (milestone or approved T&M total)."))
	amount = flt(amount)
	if amount <= 0:
		frappe.throw(_("amount must be positive"))

	if not item_code:
		# Prefer first SO item
		if not so.items:
			frappe.throw(_("Sales Order has no items; pass item_code."))
		item_code = so.items[0].item_code

	invoice = frappe.get_doc(
		{
			"doctype": "Sales Invoice",
			"customer": so.customer,
			"company": so.company,
			"project": project,
			"posting_date": nowdate(),
			"due_date": nowdate(),
			"items": [
				{
					"item_code": item_code,
					"qty": 1,
					"rate": amount,
					"sales_order": so.name,
					"project": project,
				}
			],
		}
	)
	invoice.insert(ignore_permissions=True)
	return {"sales_invoice": invoice.name, "docstatus": invoice.docstatus, "grand_total": invoice.grand_total}


def _require_finance_role() -> None:
	roles = set(frappe.get_roles())
	allowed = {
		"System Manager",
		"Accounts Manager",
		"Finance Manager",
		"Accounts User",
		"Business Owner",
	}
	if not (roles & allowed) and frappe.session.user != "Administrator":
		frappe.throw(_("Not permitted"), frappe.PermissionError)
