# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Opportunity pipeline guards — stage discipline + conversion uniqueness."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import flt


CLOSED_WON = "Closed Won"
CLOSED_LOST = "Closed Lost"


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	_sync_stage_with_status(doc)
	_require_lost_reason(doc)
	_guard_duplicate_customer_conversion(doc)


def on_update(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	_guard_duplicate_converted_project(doc)


def _sync_stage_with_status(doc) -> None:
	"""Keep sales_stage aligned when native status reaches terminal conversion states."""
	if not doc.meta.has_field("sales_stage"):
		return
	if doc.status == "Converted" and doc.sales_stage != CLOSED_WON:
		if frappe.db.exists("Sales Stage", CLOSED_WON):
			doc.sales_stage = CLOSED_WON
	elif doc.status == "Lost" and doc.sales_stage != CLOSED_LOST:
		if frappe.db.exists("Sales Stage", CLOSED_LOST):
			doc.sales_stage = CLOSED_LOST


def _require_lost_reason(doc) -> None:
	if doc.status != "Lost":
		return
	has_table = bool(doc.get("lost_reasons"))
	has_text = bool((doc.get("order_lost_reason") or "").strip())
	if not has_table and not has_text:
		frappe.throw(_("Lost Opportunity requires a lost reason."), title=_("Lost Reason Required"))


def _guard_duplicate_customer_conversion(doc) -> None:
	"""Block marking Converted when another Open→Converted path already owns this party as Customer.

	Native convert creates Customer from Lead; we only block when party is already a Customer
	and a *different* Opportunity for the same Customer is already Converted (double-win).
	"""
	if doc.status != "Converted":
		return
	if getattr(frappe.flags, "ignore_opportunity_conversion_guard", False):
		return

	customer = _resolve_customer(doc)
	if not customer:
		return

	others = frappe.get_all(
		"Opportunity",
		filters={
			"name": ["!=", doc.name],
			"status": "Converted",
			"company": doc.company,
		},
		fields=["name", "opportunity_from", "party_name", "customer_name"],
		limit_page_length=50,
	)
	for other in others:
		other_customer = None
		if other.opportunity_from == "Customer" and other.party_name == customer:
			other_customer = other.party_name
		elif other.customer_name and other.customer_name == frappe.db.get_value("Customer", customer, "customer_name"):
			# Soft match by display name is noisy; only use when party is Customer link
			if other.opportunity_from == "Customer":
				other_customer = other.party_name
		if other_customer == customer:
			# Same customer already converted on another opp — allow if amounts differ (upsell),
			# but flag when both claim the same primary win without explicit override.
			if flt(doc.opportunity_amount) and flt(doc.opportunity_amount) == flt(
				frappe.db.get_value("Opportunity", other.name, "opportunity_amount")
			):
				frappe.throw(
					_(
						"Customer {0} already has Converted Opportunity {1} with the same amount. "
						"Use a new Opportunity for upsell or set ignore flag via CRM Admin."
					).format(customer, other.name),
					title=_("Duplicate Conversion"),
				)


def _guard_duplicate_converted_project(doc) -> None:
	"""If Opportunity is Converted and a Project already links this Opportunity, do not create another via save hooks.

	Project creation itself is guarded in overrides.project; this is a soft check for linked field.
	"""
	if doc.status != "Converted":
		return
	if not frappe.db.exists("Custom Field", {"dt": "Project", "fieldname": "custom_opportunity"}):
		return
	# Informational only — hard block lives on Project.validate
	return


def _resolve_customer(doc) -> str | None:
	if doc.opportunity_from == "Customer" and doc.party_name:
		return doc.party_name
	if doc.opportunity_from == "Lead" and doc.party_name:
		# Lead may already be linked to a Customer via converted status
		lead_status = frappe.db.get_value("Lead", doc.party_name, "status")
		if lead_status == "Converted":
			# ERPNext stores customer on Lead after convert in some versions via customer field / links
			if frappe.get_meta("Lead").has_field("customer"):
				return frappe.db.get_value("Lead", doc.party_name, "customer")
	return None
