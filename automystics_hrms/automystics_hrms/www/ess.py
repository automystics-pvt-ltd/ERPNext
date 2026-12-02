# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/ess"
		raise frappe.Redirect

	context.no_cache = 1
	context.show_sidebar = False
	context.title = _("Employee Self-Service")
	context.brand_logo = "/assets/automystics_hrms/images/automystics-logo.svg"
	context.manifest_url = "/assets/automystics_hrms/ess/manifest.webmanifest"
