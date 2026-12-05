# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Enable native Proforma Invoice, letter-head branding, email templates, and print defaults."""

from __future__ import annotations

import frappe
from frappe.utils import cint

from automystics_crm.setup.print_formats_accounts import ensure_accounts_print_formats


def ensure_accounts_selling() -> None:
	"""Idempotent Accounts/Selling enablement for Automystics commercial docs."""
	steps = (
		_ensure_proforma_custom_fields,
		_ensure_sales_invoice_payment_fields,
		_ensure_letter_heads_from_company_logo,
		_ensure_email_templates,
		ensure_accounts_print_formats,
		_ensure_proforma_settings,
		_ensure_property_setters,
		_ensure_commercial_domains,
		_ensure_payment_terms_and_tc,
		_ensure_mode_of_payment_accounts,
		_ensure_accounts_settings,
		_ensure_proforma_permissions,
		_ensure_payment_entry_permissions,
		_ensure_quotation_permissions,
		_ensure_sales_order_permissions,
		_ensure_default_print_formats,
		_ensure_fiscal_year_defaults,
		_ensure_commercial_workspaces_visible,
		_ensure_selling_workspace_shortcuts,
		_ensure_commercial_modules_unblocked,
		_ensure_module_profile,
	)
	for step in steps:
		try:
			step()
		except Exception:
			frappe.log_error(title=f"automystics_crm ensure_accounts_selling: {step.__name__}")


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


COMMERCIAL_MODULES = {
	"Selling",
	"Accounts",
	"CRM",
	"Automystics CRM",
	"Projects",
	"Stock",
	"Buying",
	"Portal",
	"Contacts",
	"Printing",
}

COMMERCIAL_ROLES = {
	"System Manager",
	"Sales Manager",
	"Sales User",
	"Accounts Manager",
	"Accounts User",
	"CRM Admin",
	"Business Owner",
	"Projects Manager",
}


def _ensure_commercial_domains() -> None:
	"""Activate ERPNext domains so Selling / Accounts / Services surfaces stay available."""
	if not frappe.db.exists("DocType", "Domain Settings"):
		return
	for domain in ("Services", "Distribution", "Retail", "Manufacturing"):
		if not frappe.db.exists("Domain", domain):
			frappe.get_doc({"doctype": "Domain", "domain": domain}).insert(ignore_permissions=True)
	ds = frappe.get_single("Domain Settings")
	have = {d.domain for d in ds.active_domains}
	changed = False
	for domain in ("Services", "Distribution", "Retail"):
		if domain not in have:
			ds.append("active_domains", {"domain": domain})
			changed = True
	if changed:
		ds.save(ignore_permissions=True)


def _ensure_payment_terms_and_tc() -> None:
	"""Seed Payment Terms Templates + Terms and Conditions used on Quotation / SI."""
	if frappe.db.exists("DocType", "Payment Term") and frappe.db.exists("DocType", "Payment Terms Template"):
		terms = [
			("Net 7", 7, 100),
			("Net 15", 15, 100),
			("Net 30", 30, 100),
		]
		for term_name, days, invoice_portion in terms:
			if not frappe.db.exists("Payment Term", term_name):
				frappe.get_doc(
					{
						"doctype": "Payment Term",
						"payment_term_name": term_name,
						"invoice_portion": invoice_portion,
						"due_date_based_on": "Day(s) after invoice date",
						"credit_days": days,
					}
				).insert(ignore_permissions=True)
			tpl = term_name
			if not frappe.db.exists("Payment Terms Template", tpl):
				frappe.get_doc(
					{
						"doctype": "Payment Terms Template",
						"template_name": tpl,
						"allocate_payment_based_on_payment_terms": 1,
						"terms": [
							{
								"payment_term": term_name,
								"invoice_portion": invoice_portion,
								"due_date_based_on": "Day(s) after invoice date",
								"credit_days": days,
							}
						],
					}
				).insert(ignore_permissions=True)
		# 50% advance template
		if not frappe.db.exists("Payment Term", "Advance 50%"):
			frappe.get_doc(
				{
					"doctype": "Payment Term",
					"payment_term_name": "Advance 50%",
					"invoice_portion": 50,
					"due_date_based_on": "Day(s) after invoice date",
					"credit_days": 0,
				}
			).insert(ignore_permissions=True)
		if not frappe.db.exists("Payment Term", "Balance 50% on delivery"):
			frappe.get_doc(
				{
					"doctype": "Payment Term",
					"payment_term_name": "Balance 50% on delivery",
					"invoice_portion": 50,
					"due_date_based_on": "Day(s) after invoice date",
					"credit_days": 15,
				}
			).insert(ignore_permissions=True)
		if not frappe.db.exists("Payment Terms Template", "Advance 50 / Balance 50"):
			frappe.get_doc(
				{
					"doctype": "Payment Terms Template",
					"template_name": "Advance 50 / Balance 50",
					"allocate_payment_based_on_payment_terms": 1,
					"terms": [
						{
							"payment_term": "Advance 50%",
							"invoice_portion": 50,
							"due_date_based_on": "Day(s) after invoice date",
							"credit_days": 0,
						},
						{
							"payment_term": "Balance 50% on delivery",
							"invoice_portion": 50,
							"due_date_based_on": "Day(s) after invoice date",
							"credit_days": 15,
						},
					],
				}
			).insert(ignore_permissions=True)

	if frappe.db.exists("DocType", "Terms and Conditions"):
		tc_name = "Automystics Standard Terms"
		if not frappe.db.exists("Terms and Conditions", tc_name):
			frappe.get_doc(
				{
					"doctype": "Terms and Conditions",
					"title": tc_name,
					"selling": 1,
					"buying": 0,
					"terms": (
						"<ol>"
						"<li>Prices are in the document currency unless stated otherwise.</li>"
						"<li>Payment as per Payment Terms on this document.</li>"
						"<li>A Proforma Invoice is a commercial document only and is not a Tax Invoice.</li>"
						"<li>Delivery timelines are indicative and subject to confirmation.</li>"
						"<li>Taxes extra as applicable.</li>"
						"</ol>"
					),
				}
			).insert(ignore_permissions=True)


def _ensure_mode_of_payment_accounts() -> None:
	"""Ensure Mode of Payment rows have company default accounts (Cash / Bank)."""
	if not frappe.db.exists("DocType", "Mode of Payment"):
		return
	for company in frappe.get_all("Company", fields=["name", "default_cash_account", "default_bank_account"]):
		cash = company.default_cash_account
		bank = company.default_bank_account
		for mop_name, account in (
			("Cash", cash),
			("Cheque", bank),
			("Wire Transfer", bank),
			("Bank Draft", bank),
			("Credit Card", bank),
		):
			if not account or not frappe.db.exists("Mode of Payment", mop_name):
				continue
			mop = frappe.get_doc("Mode of Payment", mop_name)
			mop.enabled = 1
			have = {r.company: r for r in mop.accounts}
			if company.name in have:
				have[company.name].default_account = account
			else:
				mop.append(
					"accounts",
					{"company": company.name, "default_account": account},
				)
			mop.save(ignore_permissions=True)


def _upsert_custom_docperm(doctype: str, role: str, perms: dict) -> None:
	"""Insert or strengthen Custom DocPerm. Frappe uses Custom DocPerm exclusively once present."""
	if not frappe.db.exists("Role", role) or not frappe.db.exists("DocType", doctype):
		return
	name = frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0})
	payload = {
		"read": 1,
		"write": 1,
		"create": 1,
		"submit": 1,
		"cancel": 1,
		"amend": 0,
		"print": 1,
		"email": 1,
		"report": 1,
		"share": 1,
		"export": 1,
	}
	payload.update(perms)
	if name:
		doc = frappe.get_doc("Custom DocPerm", name)
		changed = False
		for key, value in payload.items():
			# never weaken an existing grant
			if hasattr(doc, key) and int(getattr(doc, key) or 0) < int(value or 0):
				setattr(doc, key, value)
				changed = True
			elif hasattr(doc, key) and key in ("amend",) and int(getattr(doc, key) or 0) != int(value or 0):
				# keep amend as requested when currently unset and we want 0
				pass
		if changed:
			doc.save(ignore_permissions=True)
		return
	row = {
		"doctype": "Custom DocPerm",
		"parent": doctype,
		"parenttype": "DocType",
		"parentfield": "permissions",
		"role": role,
		"permlevel": 0,
	}
	row.update(payload)
	frappe.get_doc(row).insert(ignore_permissions=True)


def _ensure_proforma_permissions() -> None:
	"""Proforma Invoice: keep Sales + Accounts roles (Custom DocPerm replaces DocPerm)."""
	if not frappe.db.exists("DocType", "Proforma Invoice"):
		return
	full = {
		"read": 1,
		"write": 1,
		"create": 1,
		"submit": 1,
		"cancel": 1,
		"amend": 0,
		"print": 1,
		"email": 1,
		"report": 1,
		"share": 1,
	}
	for role in (
		"Sales User",
		"Sales Manager",
		"Accounts Manager",
		"Accounts User",
		"System Manager",
		"CRM Admin",
		"Business Owner",
	):
		_upsert_custom_docperm("Proforma Invoice", role, full)
	frappe.clear_cache(doctype="Proforma Invoice")


def _ensure_payment_entry_permissions() -> None:
	"""Payment Entry had Custom DocPerm only for Finance Manager — Accounts roles lost create/read."""
	if not frappe.db.exists("DocType", "Payment Entry"):
		return
	full = {
		"read": 1,
		"write": 1,
		"create": 1,
		"submit": 1,
		"cancel": 1,
		"amend": 1,
		"print": 1,
		"email": 1,
		"report": 1,
		"share": 1,
	}
	for role in ("Accounts Manager", "Accounts User", "System Manager", "Finance Manager"):
		# Finance Manager: at least read/submit; keep create if already set
		perms = dict(full)
		if role == "Finance Manager":
			perms["create"] = 1
			perms["cancel"] = 1
			perms["amend"] = 1
		_upsert_custom_docperm("Payment Entry", role, perms)
	frappe.clear_cache(doctype="Payment Entry")


def _selling_full_perms() -> dict:
	return {
		"read": 1,
		"write": 1,
		"create": 1,
		"submit": 1,
		"cancel": 1,
		"amend": 1,
		"print": 1,
		"email": 1,
		"report": 1,
		"share": 1,
		"export": 1,
	}


def _ensure_quotation_permissions() -> None:
	"""Quotation is Sales-only by default — Accounts cannot see it in Awesome Bar / Desk."""
	if not frappe.db.exists("DocType", "Quotation"):
		return
	full = _selling_full_perms()
	# Must restate Sales/Maintenance when introducing Custom DocPerm (replaces DocPerm).
	for role in (
		"Sales User",
		"Sales Manager",
		"Maintenance User",
		"Maintenance Manager",
		"Accounts Manager",
		"Accounts User",
		"System Manager",
		"CRM Admin",
		"Business Owner",
	):
		_upsert_custom_docperm("Quotation", role, full)
	frappe.clear_cache(doctype="Quotation")


def _ensure_sales_order_permissions() -> None:
	"""Accounts User only had SO read; commercial spine needs create/submit for Accounts too."""
	if not frappe.db.exists("DocType", "Sales Order"):
		return
	full = _selling_full_perms()
	for role in (
		"Sales User",
		"Sales Manager",
		"Maintenance User",
		"Accounts Manager",
		"Accounts User",
		"Stock User",
		"System Manager",
		"CRM Admin",
		"Business Owner",
	):
		perms = dict(full)
		# Stock User: keep read-focused unless already stronger
		if role == "Stock User":
			perms = {
				"read": 1,
				"write": 0,
				"create": 0,
				"submit": 0,
				"cancel": 0,
				"amend": 0,
				"print": 1,
				"email": 1,
				"report": 1,
				"share": 0,
				"export": 1,
			}
		_upsert_custom_docperm("Sales Order", role, perms)
	frappe.clear_cache(doctype="Sales Order")


def _ensure_selling_workspace_shortcuts() -> None:
	"""Selling workspace lost DocType shortcuts (only reports left) — restore Quotation entry points."""
	if not frappe.db.exists("Workspace", "Selling"):
		return
	ws = frappe.get_doc("Workspace", "Selling")
	wanted = (
		("Quotation", "ol-offer", "blue"),
		("Sales Order", "stock", "green"),
		("Customer", "user", "orange"),
		("Sales Invoice", "file", "red"),
		("Proforma Invoice", "file", "purple"),
	)
	existing = {
		(getattr(s, "link_to", None) or getattr(s, "label", None))
		for s in (ws.shortcuts or [])
		if getattr(s, "type", None) == "DocType"
	}
	changed = False
	for link_to, icon, color in wanted:
		if not frappe.db.exists("DocType", link_to):
			continue
		if link_to in existing:
			continue
		ws.append(
			"shortcuts",
			{
				"type": "DocType",
				"label": link_to,
				"link_to": link_to,
				"icon": icon,
				"color": color,
			},
		)
		changed = True
	# Ensure a Link row for Quotation under Documents if missing
	has_quotation_link = any(
		getattr(l, "link_to", None) == "Quotation" and getattr(l, "link_type", None) == "DocType"
		for l in (ws.links or [])
	)
	if not has_quotation_link and frappe.db.exists("DocType", "Quotation"):
		# Prefer inserting after a Card Break named Documents / Sales if present
		ws.append(
			"links",
			{
				"type": "Link",
				"label": "Quotation",
				"link_type": "DocType",
				"link_to": "Quotation",
				"onboard": 1,
			},
		)
		changed = True
	if changed:
		ws.flags.ignore_links = True
		ws.flags.ignore_validate = True
		ws.save(ignore_permissions=True)
		frappe.clear_cache(doctype="Workspace")


def _ensure_default_print_formats() -> None:
	"""Set Automystics branded formats as DocType defaults when present."""
	mapping = {
		"Quotation": "Automystics Quotation",
		"Sales Invoice": "Automystics Sales Invoice",
		"Payment Entry": "Automystics Payment Receipt",
		"Sales Order": "Automystics Proforma Invoice",
	}
	for doctype, pf in mapping.items():
		if not frappe.db.exists("DocType", doctype) or not frappe.db.exists("Print Format", pf):
			continue
		name = f"{doctype}-main-default_print_format"
		if frappe.db.exists("Property Setter", name):
			frappe.db.set_value("Property Setter", name, "value", pf)
			continue
		frappe.get_doc(
			{
				"doctype": "Property Setter",
				"doctype_or_field": "DocType",
				"doc_type": doctype,
				"property": "default_print_format",
				"property_type": "Data",
				"value": pf,
				"name": name,
			}
		).insert(ignore_permissions=True)


def _ensure_fiscal_year_defaults() -> None:
	"""Ensure the active Fiscal Year covering today is linked to the default company."""
	today = frappe.utils.getdate()
	fy = frappe.db.sql(
		"""
		select name from `tabFiscal Year`
		where disabled=0 and %s between year_start_date and year_end_date
		limit 1
		""",
		(today,),
	)
	if not fy:
		return
	fy_name = fy[0][0]
	company = None
	if frappe.db.exists("DocType", "Global Defaults"):
		company = frappe.db.get_single_value("Global Defaults", "default_company")
	if not company:
		company = frappe.db.get_value("Company", {}, "name")
	if company and frappe.db.exists("Fiscal Year", fy_name):
		doc = frappe.get_doc("Fiscal Year", fy_name)
		if hasattr(doc, "companies") and not any(c.company == company for c in doc.companies):
			doc.append("companies", {"company": company})
			doc.save(ignore_permissions=True)


def _ensure_accounts_settings() -> None:
	"""Sensible Accounts Settings for payment schedule / tax template fetch."""
	if not frappe.db.exists("DocType", "Accounts Settings"):
		return
	updates = {}
	meta = frappe.get_meta("Accounts Settings")
	for field, value in (
		("automatically_fetch_payment_terms", 1),
		("show_payment_schedule_in_print", 1),
		("add_taxes_from_taxes_and_charges_template", 1),
		("add_taxes_from_item_tax_template", 1),
		("auto_reconcile_payments", 1),
	):
		if meta.has_field(field):
			updates[field] = value
	for field, value in updates.items():
		frappe.db.set_single_value("Accounts Settings", field, value)


def _ensure_commercial_workspaces_visible() -> None:
	for name in ("Accounting", "Selling", "CRM", "Automystics CRM", "Project Management"):
		if not frappe.db.exists("Workspace", name):
			continue
		frappe.db.set_value("Workspace", name, {"public": 1, "is_hidden": 0})


def _ensure_commercial_modules_unblocked() -> None:
	"""Remove Block Module rows that hide Selling/Accounts/CRM/Automystics for commercial roles."""
	users = set()
	for role in COMMERCIAL_ROLES:
		if not frappe.db.exists("Role", role):
			continue
		users.update(
			frappe.get_all(
				"Has Role",
				filters={"role": role, "parenttype": "User"},
				pluck="parent",
			)
		)
	for user in users:
		if user in ("Guest", "Administrator"):
			# Administrator has no block list usually; still clean Guest skip
			if user == "Guest":
				continue
		blocked = frappe.get_all(
			"Block Module",
			filters={"parent": user, "parenttype": "User", "module": ["in", list(COMMERCIAL_MODULES)]},
			pluck="name",
		)
		for row_name in blocked:
			frappe.delete_doc("Block Module", row_name, force=1, ignore_permissions=True)
		if blocked:
			frappe.clear_cache(user=user)


def _ensure_module_profile() -> None:
	"""Module Profile so new commercial users keep Accounts/Selling/CRM visible."""
	if not frappe.db.exists("DocType", "Module Profile"):
		return
	name = "Automystics Commercial"
	# Module Profile in Frappe stores block_modules (modules to hide), not allow-list.
	# Create empty block list = all modules visible for assigned users.
	if frappe.db.exists("Module Profile", name):
		doc = frappe.get_doc("Module Profile", name)
		# Remove commercial modules from block list if present
		keep = [b for b in doc.block_modules if b.module not in COMMERCIAL_MODULES]
		if len(keep) != len(doc.block_modules):
			doc.set("block_modules", [])
			for b in keep:
				doc.append("block_modules", {"module": b.module})
			doc.save(ignore_permissions=True)
		return
	frappe.get_doc({"doctype": "Module Profile", "module_profile_name": name, "block_modules": []}).insert(
		ignore_permissions=True
	)
