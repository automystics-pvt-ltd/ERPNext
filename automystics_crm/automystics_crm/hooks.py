app_name = "automystics_crm"
app_title = "Automystics CRM"
app_publisher = "Automystics Pvt Ltd"
app_description = "CRM and Project Management extensions on native ERPNext"
app_email = "developers@automystics.com"
app_license = "gpl-3.0"
app_logo_url = "/assets/automystics_crm/images/automystics-logo.svg"
app_home = "/desk/automystics-crm"

# Frappe Desk only renders apps[0] per installed app — ship one tile that covers CRM + PM.
# Project Management is a dedicated workspace (+ Dock rail entry); deep link:
# /desk/project-management
add_to_apps_screen = [
	{
		"name": "automystics_crm",
		"logo": "/assets/automystics_crm/images/automystics-logo.svg",
		"title": "CRM & Project Management",
		"route": app_home,
		"setup_wizard_text": "CRM commercial spine + Project Management delivery workspace.",
		"has_permission": "automystics_crm.utils.check_app_permission",
		"sequence_id": 4,
	},
]

website_context = {
	"favicon": "/assets/automystics_crm/images/automystics-favicon.svg",
	"splash_image": "/assets/automystics_crm/images/automystics-logo.svg",
}

app_include_css = ["/assets/automystics_crm/css/automystics_crm_desk.css"]
app_include_js = ["/assets/automystics_crm/js/automystics_crm_desk.js"]

use_json_request_body = True

# erpnext supplies CRM/Projects/Selling. hrms is optional until Phase 6 resource allocation
# (Employee lives in hrms on v16); do not hard-require it so staging sites without HR can install.
required_apps = ["erpnext"]

after_install = "automystics_crm.install.after_install"
after_migrate = "automystics_crm.install.after_migrate"

doc_events = {
	"Lead": {
		"validate": "automystics_crm.overrides.lead.validate",
		"after_insert": "automystics_crm.overrides.lead.after_insert",
		"on_update": "automystics_crm.overrides.lead.on_update",
	},
	"Opportunity": {
		"validate": "automystics_crm.overrides.opportunity.validate",
		"on_update": "automystics_crm.overrides.opportunity.on_update",
	},
	"Quotation": {
		"validate": "automystics_crm.overrides.quotation.validate",
	},
	"Contract": {
		"validate": "automystics_crm.overrides.contract.validate",
	},
	"Company": {
		"validate": "automystics_crm.overrides.company.validate",
		"on_update": "automystics_crm.overrides.company.on_update",
	},
	"Sales Invoice": {
		"validate": "automystics_crm.api.accounts.refresh_sales_invoice_payment_fields",
	},
	"Project": {
		"validate": "automystics_crm.overrides.project.validate",
		"on_update": "automystics_crm.overrides.project.on_update",
	},
	"Task": {
		"validate": "automystics_crm.overrides.task.validate",
	},
	"Sales Order": {
		"on_submit": "automystics_crm.overrides.sales_order.on_submit",
	},
	"Timesheet": {
		"validate": "automystics_crm.overrides.timesheet.validate",
		"on_submit": "automystics_crm.overrides.timesheet.on_submit",
	},
	"Material Request": {
		"validate": "automystics_crm.overrides.material_request.validate",
	},
	"Purchase Order": {
		"validate": "automystics_crm.overrides.purchase_order.validate",
	},
	"Issue": {
		"validate": "automystics_crm.overrides.issue.validate",
	},
}

scheduler_events = {
	"daily": [
		"automystics_crm.tasks.daily.refresh_lead_aging_and_scores",
		"automystics_crm.tasks.governance.refresh_issue_sla_breaches",
		"automystics_crm.tasks.governance.refresh_budget_variance_alerts",
	],
}

export_python_type_annotations = True
require_type_annotated_api_methods = True
