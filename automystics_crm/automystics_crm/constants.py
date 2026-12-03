# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Constants importable without a live Frappe site (unit tests / docs generators)."""

from __future__ import annotations

# Quotation additional_discount_percentage at/above this requires Finance/Accounts approval.
QUOTATION_DISCOUNT_THRESHOLD_PCT = 10.0

# Industry Project Template packs (Project Type names).
PROJECT_TEMPLATE_TYPES = [
	"IT Services",
	"Networking",
	"CCTV",
	"Solar EPC",
]

# Ordered Opportunity sales pipeline (Sales Stage masters). Closed stages last.
DEFAULT_SALES_STAGES = [
	"Discovery",
	"Qualification",
	"Solution Design",
	"Proposal",
	"Negotiation",
	"Verbal Commit",
	"Closed Won",
	"Closed Lost",
]

# Opportunity Type masters (Opportunity.opportunity_type link).
DEFAULT_OPPORTUNITY_TYPES = [
	"Sales",
	"Maintenance",
	"Services",
]

CUSTOM_ROLES = [
	"CRM Admin",
	"Marketing Manager",
	"Business Development Executive",
	"Project Director",
	"Delivery Manager",
	"Team Lead",
	"Project Coordinator",
	"Resource Manager",
	"Procurement Executive",
	"Support Manager",
	"Support Executive",
	"Business Owner",
	"Company Admin",
	"Finance Manager",
]

ROLE_PROFILES = {
	"Automystics CRM Admin": [
		"CRM Admin",
		"Sales Manager",
		"Sales User",
		"Sales Master Manager",
	],
	"Automystics Sales Manager": ["Sales Manager", "Sales User", "Employee"],
	"Automystics Sales Executive": [
		"Sales User",
		"Business Development Executive",
		"Employee",
	],
	"Automystics Marketing Manager": ["Marketing Manager", "Sales User", "Employee"],
	"Automystics Project Director": [
		"Project Director",
		"Projects Manager",
		"Projects User",
		"Employee",
	],
	"Automystics Project Manager": ["Projects Manager", "Projects User", "Employee"],
	"Automystics Delivery Manager": [
		"Delivery Manager",
		"Projects Manager",
		"Projects User",
		"Employee",
	],
	"Automystics Resource Manager": [
		"Resource Manager",
		"Projects User",
		"HR User",
		"Employee",
	],
	"Automystics Support Manager": ["Support Manager", "Support Team", "Employee"],
	"Automystics Support Executive": [
		"Support Executive",
		"Support Team",
		"Employee",
	],
	"Automystics Business Owner": [
		"Business Owner",
		"Sales Manager",
		"Projects Manager",
		"Accounts Manager",
		"Finance Manager",
		"Employee",
	],
	"Automystics Finance Approver": [
		"Finance Manager",
		"Accounts Manager",
		"Employee",
	],
}
