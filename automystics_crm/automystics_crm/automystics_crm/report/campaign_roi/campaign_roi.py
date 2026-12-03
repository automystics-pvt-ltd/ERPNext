# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	columns = [
		{"label": _("Campaign"), "fieldname": "campaign", "fieldtype": "Link", "options": "Campaign", "width": 180},
		{"label": _("Leads"), "fieldname": "leads", "fieldtype": "Int", "width": 90},
		{"label": _("Opportunities"), "fieldname": "opportunities", "fieldtype": "Int", "width": 120},
		{"label": _("Opp Amount"), "fieldname": "opportunity_amount", "fieldtype": "Currency", "width": 120},
		{"label": _("Converted Opp"), "fieldname": "converted", "fieldtype": "Int", "width": 120},
	]
	if not frappe.db.exists("DocType", "Campaign"):
		return columns, []

	campaigns = frappe.get_all("Campaign", pluck="name")
	data = []
	has_opp_campaign = frappe.get_meta("Opportunity").has_field("campaign")
	for c in campaigns:
		lead_filters = {"campaign_name": c}
		leads = frappe.db.count("Lead", lead_filters)
		if has_opp_campaign:
			opps = frappe.get_all(
				"Opportunity",
				filters={"campaign": c},
				fields=["name", "opportunity_amount", "status"],
			)
		else:
			lead_names = frappe.get_all("Lead", filters=lead_filters, pluck="name")
			opps = (
				frappe.get_all(
					"Opportunity",
					filters={"opportunity_from": "Lead", "party_name": ["in", lead_names]},
					fields=["name", "opportunity_amount", "status"],
				)
				if lead_names
				else []
			)
		amt = sum(flt(o.opportunity_amount) for o in opps)
		converted = sum(1 for o in opps if o.status == "Converted")
		data.append(
			{
				"campaign": c,
				"leads": leads,
				"opportunities": len(opps),
				"opportunity_amount": amt,
				"converted": converted,
			}
		)
	# Empty DB → empty rows (zeros not mocked campaigns)
	return columns, data
