# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Optional Project enforcement on Purchase Order."""

from __future__ import annotations

import frappe
from frappe import _


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	if not frappe.conf.get("automystics_require_project_on_po"):
		return
	if not doc.get("project"):
		frappe.throw(
			_("Project is required on Purchase Order (site setting automystics_require_project_on_po)."),
			title=_("Project Required"),
		)
