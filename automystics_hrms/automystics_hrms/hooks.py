app_name = "automystics_hrms"
app_title = "Automystics HRMS"
app_publisher = "Automystics Pvt Ltd"
app_description = "Automystics extensions for Frappe HR: roles, audit, location consent, FnF checklist, dashboards"
app_email = "developers@automystics.com"
app_license = "gpl-3.0"
app_logo_url = "/assets/automystics_hrms/images/automystics-logo.svg"
app_home = "/desk/automystics-hr"

add_to_apps_screen = [
	{
		"name": "automystics_hrms",
		"logo": "/assets/automystics_hrms/images/automystics-logo.svg",
		"title": "Automystics HRMS",
		"route": app_home,
		"setup_wizard_text": "Automystics HR extensions on native Frappe HR.",
		"has_permission": "automystics_hrms.utils.check_app_permission",
		"sequence_id": 3,
	}
]

website_context = {
	"favicon": "/assets/automystics_hrms/images/automystics-favicon.svg",
	"splash_image": "/assets/automystics_hrms/images/automystics-logo.svg",
}

app_include_css = ["/assets/automystics_hrms/css/automystics_desk.css"]
app_include_js = ["/assets/automystics_hrms/js/automystics_desk.js"]

doctype_js = {
	"Salary Slip": "public/js/salary_slip.js",
}

website_route_rules = [
	{"from_route": "/hr-home", "to_route": "hr_home"},
	{"from_route": "/ess", "to_route": "ess"},
	{"from_route": "/hr-help", "to_route": "hr_help"},
]

# Prefer persona home for Employee desk users when configured via boot.
# Individual users can still open Desk apps; ESS is at /ess.

use_json_request_body = True

required_apps = ["erpnext", "hrms"]

after_install = "automystics_hrms.install.after_install"
after_migrate = "automystics_hrms.install.after_migrate"

doc_events = {
	"Employee Checkin": {
		"validate": "automystics_hrms.overrides.employee_checkin.validate",
	},
	"Payroll Entry": {
		"validate": "automystics_hrms.overrides.payroll_entry.validate",
		"on_submit": "automystics_hrms.overrides.payroll_entry.on_submit",
	},
}

on_session_creation = ["automystics_hrms.auth.on_session_creation"]
on_logout = ["automystics_hrms.auth.on_logout"]

scheduler_events = {
	"daily": [
		"automystics_hrms.tasks.daily.send_leave_balance_reminders",
		"automystics_hrms.tasks.daily.send_missing_checkout_reminders",
		"automystics_hrms.tasks.daily.send_employee_document_expiry_alerts",
		"automystics_hrms.tasks.daily.send_ops_digest",
		"automystics_hrms.tasks.daily.apply_data_retention_flags",
	],
}

export_python_type_annotations = True
require_type_annotated_api_methods = True
