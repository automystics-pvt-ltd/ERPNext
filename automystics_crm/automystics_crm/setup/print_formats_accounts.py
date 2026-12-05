# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Branded Jinja print formats for commercial documents (Letter Head supplies logo)."""

from __future__ import annotations

import frappe

_COMMON_CSS = """
<style>
.am-doc { font-family: system-ui, -apple-system, Segoe UI, sans-serif; font-size: 11px; color: #1d2939; }
.am-doc h1 { font-size: 18px; margin: 0 0 4px; color: #1f3a5f; }
.am-doc .meta { color: #667085; margin-bottom: 12px; }
.am-doc table.items { width: 100%; border-collapse: collapse; margin-top: 12px; }
.am-doc table.items th, .am-doc table.items td { border: 1px solid #d0d5dd; padding: 6px 8px; text-align: left; }
.am-doc table.items th { background: #f2f4f7; }
.am-doc .totals { width: 280px; margin-left: auto; margin-top: 12px; }
.am-doc .totals td { padding: 4px 0; }
.am-doc .badge { display:inline-block; padding:2px 8px; border-radius:4px; background:#eef2ff; color:#3538cd; font-size:10px; }
.am-doc .footer { margin-top: 24px; border-top: 1px solid #d0d5dd; padding-top: 8px; color: #667085; }
</style>
"""


def ensure_accounts_print_formats() -> None:
	specs = [
		("Automystics Quotation", "Quotation", _quotation_html()),
		("Automystics Sales Invoice", "Sales Invoice", _sales_invoice_html()),
		("Automystics Payment Receipt", "Payment Entry", _payment_html()),
		# Proforma PDF is rendered from a Sales Order copy by ERPNext core
		("Automystics Proforma Invoice", "Sales Order", _proforma_so_html()),
	]
	for name, doctype, html in specs:
		if not frappe.db.exists("DocType", doctype):
			continue
		_upsert_print_format(name, doctype, html)


def _upsert_print_format(name: str, doctype: str, html: str) -> None:
	if frappe.db.exists("Print Format", name):
		doc = frappe.get_doc("Print Format", name)
		doc.html = html
		doc.custom_format = 1
		doc.print_format_type = "Jinja"
		doc.doc_type = doctype
		doc.disabled = 0
		doc.save(ignore_permissions=True)
		return
	frappe.get_doc(
		{
			"doctype": "Print Format",
			"name": name,
			"doc_type": doctype,
			"standard": "No",
			"custom_format": 1,
			"print_format_type": "Jinja",
			"html": html,
			"disabled": 0,
		}
	).insert(ignore_permissions=True)


def _quotation_html() -> str:
	return (
		_COMMON_CSS
		+ """
<div class="am-doc">
  <h1>Quotation</h1>
  <div class="meta">{{ doc.name }} · {{ doc.get_formatted("transaction_date") }} · Status: {{ doc.status }}</div>
  <p><strong>Customer:</strong> {{ doc.customer_name or doc.party_name }}<br>
  {% if doc.valid_till %}<strong>Valid till:</strong> {{ doc.get_formatted("valid_till") }}<br>{% endif %}
  {% if doc.payment_terms_template %}<strong>Payment terms:</strong> {{ doc.payment_terms_template }}{% endif %}</p>
  <table class="items">
    <thead><tr><th>#</th><th>Item</th><th>Qty</th><th>UOM</th><th>Rate</th><th>Amount</th></tr></thead>
    <tbody>
    {% for item in doc.items %}
      <tr>
        <td>{{ item.idx }}</td>
        <td>{{ item.item_name or item.item_code }}<br><span style="color:#667085">{{ item.description or "" }}</span></td>
        <td>{{ item.qty }}</td><td>{{ item.uom }}</td>
        <td>{{ item.get_formatted("rate") }}</td><td>{{ item.get_formatted("amount") }}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
  <table class="totals">
    <tr><td>Net Total</td><td style="text-align:right">{{ doc.get_formatted("net_total") }}</td></tr>
    <tr><td>Taxes</td><td style="text-align:right">{{ doc.get_formatted("total_taxes_and_charges") }}</td></tr>
    <tr><td><strong>Grand Total</strong></td><td style="text-align:right"><strong>{{ doc.get_formatted("grand_total") }}</strong></td></tr>
  </table>
  {% if doc.terms %}<div class="footer"><strong>Terms</strong><br>{{ doc.terms }}</div>{% endif %}
</div>
"""
	)


def _sales_invoice_html() -> str:
	return (
		_COMMON_CSS
		+ """
<div class="am-doc">
  <h1>Tax Invoice</h1>
  <div class="meta">{{ doc.name }} · {{ doc.get_formatted("posting_date") }} · <span class="badge">{{ doc.status }}</span></div>
  <p><strong>Customer:</strong> {{ doc.customer_name }} ({{ doc.customer }})<br>
  {% if doc.company_gstin or doc.billing_address_gstin %}<strong>GSTIN:</strong> {{ doc.company_gstin or doc.billing_address_gstin }}<br>{% endif %}
  <strong>Outstanding:</strong> {{ doc.get_formatted("outstanding_amount") }}</p>
  <table class="items">
    <thead><tr><th>#</th><th>Item</th><th>Qty</th><th>Rate</th><th>Amount</th></tr></thead>
    <tbody>
    {% for item in doc.items %}
      <tr>
        <td>{{ item.idx }}</td>
        <td>{{ item.item_name or item.item_code }}</td>
        <td>{{ item.qty }}</td><td>{{ item.get_formatted("rate") }}</td><td>{{ item.get_formatted("amount") }}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
  <table class="totals">
    <tr><td>Net Total</td><td style="text-align:right">{{ doc.get_formatted("net_total") }}</td></tr>
    <tr><td>Taxes</td><td style="text-align:right">{{ doc.get_formatted("total_taxes_and_charges") }}</td></tr>
    <tr><td><strong>Grand Total</strong></td><td style="text-align:right"><strong>{{ doc.get_formatted("grand_total") }}</strong></td></tr>
    <tr><td>Outstanding</td><td style="text-align:right">{{ doc.get_formatted("outstanding_amount") }}</td></tr>
  </table>
  {% if doc.terms %}<div class="footer">{{ doc.terms }}</div>{% endif %}
</div>
"""
	)


def _payment_html() -> str:
	return (
		_COMMON_CSS
		+ """
<div class="am-doc">
  <h1>Payment Receipt</h1>
  <div class="meta">{{ doc.name }} · {{ doc.get_formatted("posting_date") }} · {{ doc.payment_type }}</div>
  <p><strong>Party:</strong> {{ doc.party_name or doc.party }}<br>
  <strong>Mode:</strong> {{ doc.mode_of_payment or "—" }}<br>
  <strong>Reference:</strong> {{ doc.reference_no or "—" }} ({{ doc.get_formatted("reference_date") if doc.reference_date else "—" }})<br>
  <strong>Amount:</strong> {{ doc.get_formatted("paid_amount") }}</p>
  {% if doc.references %}
  <table class="items">
    <thead><tr><th>Invoice / Order</th><th>Type</th><th>Allocated</th></tr></thead>
    <tbody>
    {% for ref in doc.references %}
      <tr>
        <td>{{ ref.reference_name }}</td>
        <td>{{ ref.reference_doctype }}</td>
        <td>{{ ref.get_formatted("allocated_amount") }}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
  {% endif %}
  {% if doc.remarks %}<div class="footer">{{ doc.remarks }}</div>{% endif %}
</div>
"""
	)


def _proforma_so_html() -> str:
	return (
		_COMMON_CSS
		+ """
<div class="am-doc">
  <h1>Proforma Invoice {% if doc.proforma_no %}{{ doc.proforma_no }}{% endif %}</h1>
  <div class="meta">
    <span class="badge">Commercial document — not a Tax Invoice</span>
    · Based on Sales Order {{ doc.name }}
    {% if doc.proforma_date %} · {{ frappe.format(doc.proforma_date, {"fieldtype":"Date"}) }}{% endif %}
  </div>
  <p><strong>Customer:</strong> {{ doc.customer_name }}<br>
  <strong>Company:</strong> {{ doc.company }}</p>
  <table class="items">
    <thead><tr><th>#</th><th>Item</th>{% if not doc.hide_item_qty %}<th>Qty</th><th>Rate</th>{% endif %}<th>Amount</th></tr></thead>
    <tbody>
    {% for item in doc.items %}
      <tr>
        <td>{{ item.idx }}</td>
        <td>{{ item.item_name or item.item_code }}<br><span style="color:#667085">{{ item.description or "" }}</span></td>
        {% if not doc.hide_item_qty %}<td>{{ item.qty }}</td><td>{{ item.get_formatted("rate") }}</td>{% endif %}
        <td>{{ item.get_formatted("amount") }}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
  <table class="totals">
    <tr><td><strong>Grand Total</strong></td><td style="text-align:right"><strong>{{ doc.get_formatted("grand_total") }}</strong></td></tr>
  </table>
  <div class="footer">This Proforma Invoice does not create Accounts Receivable or General Ledger entries.
  A Tax Invoice (Sales Invoice) will be issued separately.</div>
</div>
"""
	)
