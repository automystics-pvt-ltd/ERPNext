app_name = "automystics_hrms"
app_title = "Automystics HRMS"
app_publisher = "Automystics Pvt Ltd"
app_description = "Automystics extensions for Frappe HR: roles, audit, location consent, FnF checklist, dashboards"
app_email = "developers@automystics.com"
app_license = "gpl-3.0"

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
	],
}

export_python_type_annotations = True
require_type_annotated_api_methods = True
