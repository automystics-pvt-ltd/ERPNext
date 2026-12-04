# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Customer commercial + AR statement — reads Sales Invoice / Payment Entry (no parallel ledger)."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import flt, getdate


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
		{"label": _("Date"), "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
		{"label": _("Document"), "fieldname": "voucher_no", "fieldtype": "Dynamic Link", "options": "voucher_type", "width": 160},
		{"label": _("Type"), "fieldname": "voucher_type", "fieldtype": "Data", "width": 120},
		{"label": _("Debit"), "fieldname": "debit", "fieldtype": "Currency", "width": 110},
		{"label": _("Credit"), "fieldname": "credit", "fieldtype": "Currency", "width": 110},
		{"label": _("Outstanding"), "fieldname": "outstanding", "fieldtype": "Currency", "width": 110},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 120},
	]
	if not filters.get("customer"):
		frappe.msgprint(_("Please select Customer"))
		return columns, []

	customer = filters.customer
	company = filters.get("company")
	from_date = getdate(filters.from_date) if filters.get("from_date") else None
	to_date = getdate(filters.to_date) if filters.get("to_date") else None

	rows = []
	si_filters = {"customer": customer, "docstatus": 1}
	if company:
		si_filters["company"] = company
	for si in frappe.get_all(
		"Sales Invoice",
		filters=si_filters,
		fields=["name", "posting_date", "grand_total", "outstanding_amount", "status", "is_return"],
		order_by="posting_date asc",
	):
		if from_date and getdate(si.posting_date) < from_date:
			continue
		if to_date and getdate(si.posting_date) > to_date:
			continue
		if filters.get("invoice_status") and si.status != filters.invoice_status:
			continue
		debit = flt(si.grand_total) if not si.is_return else 0
		credit = abs(flt(si.grand_total)) if si.is_return else 0
		rows.append(
			{
				"posting_date": si.posting_date,
				"voucher_no": si.name,
				"voucher_type": "Sales Invoice",
				"debit": debit,
				"credit": credit,
				"outstanding": flt(si.outstanding_amount),
				"status": si.status,
			}
		)

	pe_filters = {"party_type": "Customer", "party": customer, "docstatus": 1, "payment_type": "Receive"}
	if company:
		pe_filters["company"] = company
	for pe in frappe.get_all(
		"Payment Entry",
		filters=pe_filters,
		fields=["name", "posting_date", "paid_amount", "unallocated_amount"],
		order_by="posting_date asc",
	):
		if from_date and getdate(pe.posting_date) < from_date:
			continue
		if to_date and getdate(pe.posting_date) > to_date:
			continue
		if filters.get("payment_status") == "Unallocated" and flt(pe.unallocated_amount) <= 0:
			continue
		rows.append(
			{
				"posting_date": pe.posting_date,
				"voucher_no": pe.name,
				"voucher_type": "Payment Entry",
				"debit": 0,
				"credit": flt(pe.paid_amount),
				"outstanding": flt(pe.unallocated_amount),
				"status": "Received",
			}
		)

	rows.sort(key=lambda r: (r["posting_date"] or getdate("2000-01-01"), r["voucher_type"], r["voucher_no"]))
	return columns, rows


def get_filters():
	return [
		{"fieldname": "customer", "label": _("Customer"), "fieldtype": "Link", "options": "Customer", "reqd": 1},
		{"fieldname": "company", "label": _("Company"), "fieldtype": "Link", "options": "Company"},
		{"fieldname": "from_date", "label": _("From Date"), "fieldtype": "Date"},
		{"fieldname": "to_date", "label": _("To Date"), "fieldtype": "Date"},
		{
			"fieldname": "invoice_status",
			"label": _("Invoice Status"),
			"fieldtype": "Select",
			"options": "\nUnpaid\nPartly Paid\nPaid\nOverdue",
		},
		{
			"fieldname": "payment_status",
			"label": _("Payment Filter"),
			"fieldtype": "Select",
			"options": "\nUnallocated",
		},
	]
