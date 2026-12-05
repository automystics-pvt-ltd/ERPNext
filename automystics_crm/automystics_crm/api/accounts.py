# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Accounts helpers — Proforma from Quotation/SO; customer statement summary (read-only)."""

from __future__ import annotations

import json

import frappe
from frappe import _
from frappe.utils import flt, getdate, nowdate


@frappe.whitelist()
def create_proforma_from_sales_order(sales_order: str, quotation: str | None = None) -> dict:
	"""Issue native Proforma Invoice for a submitted Sales Order (no GL)."""
	_require_selling_or_accounts()
	if not sales_order or not frappe.db.exists("Sales Order", sales_order):
		frappe.throw(_("Valid Sales Order is required"))
	so = frappe.get_doc("Sales Order", sales_order)
	if so.docstatus != 1:
		frappe.throw(_("Sales Order must be submitted before creating a Proforma Invoice"))

	items = [
		{"so_detail": row.name, "qty": row.qty, "amount": row.amount, "description": row.description}
		for row in so.items
	]
	# Prefer native maker (insert+submit+PDF). If PDF engine fails in headless, keep Draft.
	name = None
	pdf_error = None
	try:
		from erpnext.selling.doctype.proforma_invoice.proforma_invoice import make_proforma_invoice

		name = make_proforma_invoice(so.name, json.dumps(items), based_on="Quantity")
	except Exception as e:
		pdf_error = str(e)[:300]
		proforma = frappe.new_doc("Proforma Invoice")
		proforma.sales_order = so.name
		proforma.based_on = "Quantity"
		for row in items:
			proforma.append("items", row)
		proforma.insert(ignore_permissions=True)
		name = proforma.name
		frappe.log_error(title="Proforma submit/PDF deferred", message=pdf_error)

	if quotation and frappe.db.exists("Quotation", quotation):
		if frappe.get_meta("Proforma Invoice").has_field("custom_quotation"):
			frappe.db.set_value("Proforma Invoice", name, "custom_quotation", quotation)
	if frappe.get_meta("Proforma Invoice").has_field("custom_is_commercial_document"):
		frappe.db.set_value("Proforma Invoice", name, "custom_is_commercial_document", 1)
	return {
		"proforma_invoice": name,
		"sales_order": so.name,
		"quotation": quotation,
		"posts_to_gl": False,
		"docstatus": frappe.db.get_value("Proforma Invoice", name, "docstatus"),
		"pdf_error": pdf_error,
	}


@frappe.whitelist()
def create_proforma_from_quotation(quotation: str) -> dict:
	"""Quotation → Sales Order (if needed) → Proforma Invoice.

	Does not create Sales Invoice or GL. Uses native ERPNext Proforma Invoice.
	"""
	_require_selling_or_accounts()
	if not quotation or not frappe.db.exists("Quotation", quotation):
		frappe.throw(_("Valid Quotation is required"))
	q = frappe.get_doc("Quotation", quotation)
	if q.docstatus != 1:
		frappe.throw(_("Quotation must be submitted (and approved) before Proforma"))

	so_name = frappe.db.get_value(
		"Sales Order Item",
		{"prevdoc_docname": quotation, "docstatus": 1},
		"parent",
	)
	if not so_name:
		# Create SO from Quotation via standard mapper
		from erpnext.selling.doctype.quotation.quotation import make_sales_order

		so = make_sales_order(quotation)
		so.flags.ignore_permissions = True
		so.insert()
		so.submit()
		so_name = so.name

	return create_proforma_from_sales_order(so_name, quotation=quotation)


@frappe.whitelist()
def get_sales_invoice_payment_summary(sales_invoice: str) -> dict:
	"""Payment figures derived from SI outstanding (source of truth)."""
	if not sales_invoice or not frappe.db.exists("Sales Invoice", sales_invoice):
		frappe.throw(_("Sales Invoice not found"))
	si = frappe.get_doc("Sales Invoice", sales_invoice)
	grand = flt(si.grand_total)
	outstanding = flt(si.outstanding_amount)
	received = flt(grand - outstanding) if si.docstatus == 1 else 0
	pct = (received / grand * 100.0) if grand else 0.0
	last_date = frappe.db.sql(
		"""
		select max(pe.posting_date)
		from `tabPayment Entry` pe
		inner join `tabPayment Entry Reference` per on per.parent=pe.name
		where pe.docstatus=1 and per.reference_doctype=%s and per.reference_name=%s
		""",
		("Sales Invoice", sales_invoice),
	)
	last_payment_date = last_date[0][0] if last_date and last_date[0][0] else None
	return {
		"invoice_amount": grand,
		"amount_received": received,
		"outstanding_amount": outstanding,
		"payment_percentage": pct,
		"last_payment_date": last_payment_date,
		"status": si.status,
		"payment_status_label": si.status,
	}


@frappe.whitelist()
def get_customer_account_summary(
	customer: str,
	company: str | None = None,
	from_date: str | None = None,
	to_date: str | None = None,
) -> dict:
	"""Aggregates from live DocTypes / AR — no parallel ledger."""
	if not customer or not frappe.db.exists("Customer", customer):
		frappe.throw(_("Customer is required"))
	company = company or frappe.db.get_value("Global Defaults", None, "default_company")
	from_date = getdate(from_date) if from_date else getdate(f"{nowdate()[:4]}-01-01")
	to_date = getdate(to_date) if to_date else getdate(nowdate())

	def _count(doctype: str, filters: dict) -> int:
		if not frappe.db.exists("DocType", doctype):
			return 0
		return frappe.db.count(doctype, filters)

	q_filters = {"party_name": customer, "docstatus": ["<", 2]}
	si_filters = {"customer": customer, "docstatus": 1, "company": company} if company else {
		"customer": customer,
		"docstatus": 1,
	}
	si_params: list = [customer]
	company_sql = ""
	if company:
		company_sql = " and company=%s "
		si_params.append(company)
	si_params.extend([from_date, to_date])
	invoiced = frappe.db.sql(
		f"""
		select ifnull(sum(grand_total),0), ifnull(sum(outstanding_amount),0)
		from `tabSales Invoice`
		where customer=%s and docstatus=1 and is_return=0
		{company_sql}
		and posting_date between %s and %s
		""",
		tuple(si_params),
	)[0]

	od_params: list = [customer, nowdate()]
	od_company_sql = ""
	if company:
		od_company_sql = " and company=%s "
		od_params.append(company)
	overdue = frappe.db.sql(
		f"""
		select ifnull(sum(outstanding_amount),0)
		from `tabSales Invoice`
		where customer=%s and docstatus=1 and outstanding_amount>0
		and due_date < %s and is_return=0
		{od_company_sql}
		""",
		tuple(od_params),
	)[0][0]

	proforma_count = 0
	if frappe.db.exists("DocType", "Proforma Invoice"):
		proforma_count = frappe.db.sql(
			"""
			select count(*) from `tabProforma Invoice` pi
			where pi.docstatus=1 and pi.customer=%s
			""",
			(customer,),
		)[0][0]

	adv_params: list = [customer]
	adv_company_sql = ""
	if company:
		adv_company_sql = " and company=%s "
		adv_params.append(company)
	advance = frappe.db.sql(
		f"""
		select ifnull(sum(unallocated_amount),0) from `tabPayment Entry`
		where party_type='Customer' and party=%s and docstatus=1 and payment_type='Receive'
		{adv_company_sql}
		""",
		tuple(adv_params),
	)[0][0]

	return {
		"customer": customer,
		"customer_name": frappe.db.get_value("Customer", customer, "customer_name"),
		"company": company,
		"from_date": str(from_date),
		"to_date": str(to_date),
		"total_quotations": _count("Quotation", q_filters),
		"total_proforma_invoices": proforma_count,
		"total_sales_invoices": frappe.db.count("Sales Invoice", si_filters),
		"total_invoiced_amount": flt(invoiced[0]),
		"outstanding_amount": flt(invoiced[1]),
		"total_received_amount": flt(invoiced[0] - invoiced[1]),
		"overdue_amount": flt(overdue),
		"advance_payments": flt(advance),
	}


def refresh_sales_invoice_payment_fields(doc, method=None) -> None:
	"""Keep custom payment summary fields in sync on validate (SI)."""
	if cint_safe(doc.docstatus) == 2:
		return
	grand = flt(doc.grand_total)
	outstanding = flt(doc.outstanding_amount)
	received = flt(grand - outstanding) if cint_safe(doc.docstatus) == 1 else 0.0
	if doc.meta.has_field("custom_amount_received"):
		doc.custom_amount_received = received
	if doc.meta.has_field("custom_payment_percentage"):
		doc.custom_payment_percentage = (received / grand * 100.0) if grand else 0.0
	if doc.meta.has_field("custom_payment_status_label"):
		doc.custom_payment_status_label = doc.status
	if doc.meta.has_field("custom_last_payment_date") and doc.name and cint_safe(doc.docstatus) == 1:
		summary = get_sales_invoice_payment_summary(doc.name)
		doc.custom_last_payment_date = summary.get("last_payment_date")


def cint_safe(v) -> int:
	try:
		return int(v or 0)
	except Exception:
		return 0


def _require_selling_or_accounts() -> None:
	roles = set(frappe.get_roles())
	allowed = {
		"System Manager",
		"Sales Manager",
		"Sales User",
		"Accounts Manager",
		"Accounts User",
		"CRM Admin",
		"Business Owner",
	}
	if not (roles & allowed) and frappe.session.user != "Administrator":
		frappe.throw(_("Not permitted"), frappe.PermissionError)
