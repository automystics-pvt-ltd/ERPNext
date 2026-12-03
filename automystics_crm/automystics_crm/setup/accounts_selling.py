# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Enable native Proforma Invoice, letter-head branding, email templates, and print defaults."""

from __future__ import annotations

import frappe
from frappe.utils import cint

from automystics_crm.setup.print_formats_accounts import ensure_accounts_print_formats


def ensure_accounts_selling() -> None:
	"""Idempotent Accounts/Selling enablement for Automystics commercial docs."""
	_ensure_proforma_custom_fields()
	_ensure_sales_invoice_payment_fields()
	_ensure_letter_heads_from_company_logo()
	_ensure_email_templates()
	ensure_accounts_print_formats()
	_ensure_proforma_settings()
	_ensure_property_setters()


def _ensure_proforma_settings() -> None:
	if not frappe.db.exists("DocType", "Proforma Invoice"):
		return
	if not frappe.db.exists("DocType", "Selling Settings"):
		return
	frappe.db.set_single_value("Selling Settings", "enable_proforma_invoice", 1)
	# Prefer Automystics branded SO print when present; else ERPNext stock Proforma Invoice
	preferred = "Automystics Proforma Invoice"
	fallback = "Proforma Invoice"
	pf = preferred if frappe.db.exists("Print Format", preferred) else fallback
	if frappe.db.exists("Print Format", pf):
		frappe.db.set_single_value("Selling Settings", "default_proforma_print_format", pf)
	tpl = "Automystics Proforma Invoice Email"
	if frappe.db.exists("Email Template", tpl):
		frappe.db.set_single_value("Selling Settings", "proforma_email_template", tpl)


def _ensure_proforma_custom_fields() -> None:
	"""Trace Quotation → SO → Proforma without inventing a parallel DocType."""
	if not frappe.db.exists("DocType", "Proforma Invoice"):
		return
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

	create_custom_fields(
		{
			"Proforma Invoice": [
				{
					"fieldname": "custom_quotation",
					"label": "Quotation",
					"fieldtype": "Link",
					"options": "Quotation",
					"insert_after": "sales_order",
					"read_only": 1,
				},
				{
					"fieldname": "custom_is_commercial_document",
					"label": "Commercial Document (No GL)",
					"fieldtype": "Check",
					"default": "1",
					"read_only": 1,
					"insert_after": "custom_quotation",
					"description": "Proforma Invoice never posts to the General Ledger or Accounts Receivable.",
				},
			]
		},
		ignore_validate=True,
		update=True,
	)


def _ensure_sales_invoice_payment_fields() -> None:
	"""Read-only payment summary fields sourced from outstanding / paid amounts."""
	if not frappe.db.exists("DocType", "Sales Invoice"):
		return
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

	create_custom_fields(
		{
			"Sales Invoice": [
				{
					"fieldname": "custom_payment_summary_section",
					"label": "Payment Summary",
					"fieldtype": "Section Break",
					"insert_after": "outstanding_amount",
					"collapsible": 1,
				},
				{
					"fieldname": "custom_amount_received",
					"label": "Total Amount Received",
					"fieldtype": "Currency",
					"options": "currency",
					"read_only": 1,
					"insert_after": "custom_payment_summary_section",
				},
				{
					"fieldname": "custom_payment_percentage",
					"label": "Payment %",
					"fieldtype": "Percent",
					"read_only": 1,
					"insert_after": "custom_amount_received",
				},
				{
					"fieldname": "custom_column_break_payment",
					"fieldtype": "Column Break",
					"insert_after": "custom_payment_percentage",
				},
				{
					"fieldname": "custom_last_payment_date",
					"label": "Last Payment Date",
					"fieldtype": "Date",
					"read_only": 1,
					"insert_after": "custom_column_break_payment",
				},
				{
					"fieldname": "custom_payment_status_label",
					"label": "Payment Status Label",
					"fieldtype": "Data",
					"read_only": 1,
					"insert_after": "custom_last_payment_date",
				},
			]
		},
		ignore_validate=True,
		update=True,
	)


def _ensure_letter_heads_from_company_logo() -> None:
	"""Ensure each Company with a logo has a default Letter Head that embeds it."""
	if not frappe.db.exists("DocType", "Letter Head"):
		return
	companies = frappe.get_all("Company", fields=["name", "company_logo", "default_letter_head"])
	for company in companies:
		logo = company.get("company_logo")
		if not logo:
			continue
		lh_name = f"{company.name} Letter Head"
		html = _letter_head_html(company.name, logo)
		if frappe.db.exists("Letter Head", lh_name):
			doc = frappe.get_doc("Letter Head", lh_name)
			doc.content = html
			doc.image = logo
			doc.disabled = 0
			doc.is_default = 1
			doc.save(ignore_permissions=True)
		else:
			doc = frappe.get_doc(
				{
					"doctype": "Letter Head",
					"letter_head_name": lh_name,
					"source": "Image",
					"image": logo,
					"content": html,
					"is_default": 1,
					"disabled": 0,
				}
			)
			# source Image may require different fields across versions
			try:
				doc.insert(ignore_permissions=True)
			except Exception:
				doc = frappe.get_doc(
					{
						"doctype": "Letter Head",
						"letter_head_name": lh_name,
						"content": html,
						"is_default": 1,
						"disabled": 0,
					}
				)
				doc.insert(ignore_permissions=True)
		frappe.db.set_value("Company", company.name, "default_letter_head", lh_name)
		# Prefer Automystics letter head over grey default
		frappe.db.sql(
			"update `tabLetter Head` set is_default=0 where name!=%s and is_default=1",
			lh_name,
		)
		frappe.db.set_value("Letter Head", lh_name, "is_default", 1)


def _letter_head_html(company_name: str, logo_url: str) -> str:
	safe_name = frappe.utils.escape_html(company_name)
	safe_logo = frappe.utils.escape_html(logo_url)
	return f"""
<div class="letter-head" style="display:flex;align-items:center;gap:16px;padding:8px 0 12px;border-bottom:2px solid #1f3a5f;">
  <img src="{safe_logo}" alt="{safe_name}" style="max-height:72px;max-width:160px;object-fit:contain;">
  <div>
    <div style="font-size:18px;font-weight:600;color:#1f3a5f;">{safe_name}</div>
    <div style="font-size:11px;color:#667085;">Commercial document</div>
  </div>
</div>
""".strip()


def _ensure_email_templates() -> None:
	templates = [
		{
			"name": "Automystics Quotation Email",
			"subject": "Quotation {{ doc.name }} from {{ doc.company }}",
			"response": (
				"<p>Dear {{ doc.customer_name or doc.party_name }},</p>"
				"<p>Please find attached Quotation <strong>{{ doc.name }}</strong>.</p>"
				"<p>Valid till: {{ doc.valid_till or \"—\" }}<br>"
				"Grand Total: {{ doc.get_formatted(\"grand_total\") if doc.grand_total else \"\" }}</p>"
				"<p>Regards,<br>{{ doc.company }}</p>"
			),
		},
		{
			"name": "Automystics Proforma Invoice Email",
			"subject": "Proforma Invoice {{ doc.name }}",
			"response": (
				"<p>Dear Customer,</p>"
				"<p>Please find attached Proforma Invoice <strong>{{ doc.name }}</strong>.</p>"
				"<p><em>This is a commercial document only and does not create an accounting entry "
				"or tax invoice.</em></p>"
				"<p>Regards</p>"
			),
		},
		{
			"name": "Automystics Sales Invoice Email",
			"subject": "Tax Invoice {{ doc.name }} from {{ doc.company }}",
			"response": (
				"<p>Dear {{ doc.customer_name }},</p>"
				"<p>Please find attached Tax Invoice <strong>{{ doc.name }}</strong>.</p>"
				"<p>Grand Total: {{ doc.get_formatted(\"grand_total\") }}<br>"
				"Outstanding: {{ doc.get_formatted(\"outstanding_amount\") }}</p>"
				"<p>Regards,<br>{{ doc.company }}</p>"
			),
		},
		{
			"name": "Automystics Payment Receipt Email",
			"subject": "Payment Receipt {{ doc.name }}",
			"response": (
				"<p>Dear {{ doc.party_name }},</p>"
				"<p>We have received your payment. Receipt: <strong>{{ doc.name }}</strong>.</p>"
				"<p>Amount: {{ doc.get_formatted(\"paid_amount\") }}<br>"
				"Mode: {{ doc.mode_of_payment or \"—\" }}<br>"
				"Reference: {{ doc.reference_no or \"—\" }}</p>"
				"<p>Regards,<br>{{ doc.company }}</p>"
			),
		},
	]
	for row in templates:
		if frappe.db.exists("Email Template", row["name"]):
			doc = frappe.get_doc("Email Template", row["name"])
			doc.subject = row["subject"]
			if doc.meta.has_field("response_html"):
				doc.response_html = row["response"]
			elif doc.meta.has_field("response"):
				doc.response = row["response"]
			doc.save(ignore_permissions=True)
			continue
		payload = {
			"doctype": "Email Template",
			"name": row["name"],
			"subject": row["subject"],
			"use_html": 1,
		}
		if frappe.get_meta("Email Template").has_field("response_html"):
			payload["response_html"] = row["response"]
		else:
			payload["response"] = row["response"]
		frappe.get_doc(payload).insert(ignore_permissions=True)


def _ensure_property_setters() -> None:
	"""Hint default email templates on Quotation / SI where Property Setter helps Desk UX."""
	# Soft defaults only — do not force print formats over user choices.
	_ = cint  # keep import used for future size checks
