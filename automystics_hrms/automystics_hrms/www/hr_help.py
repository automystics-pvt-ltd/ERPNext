# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

import frappe


def get_context(context):
	context.no_cache = 1
	context.show_sidebar = False
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/hr-help"
		raise frappe.Redirect
