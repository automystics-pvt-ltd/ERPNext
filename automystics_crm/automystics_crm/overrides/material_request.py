# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Enforce Project on Material Request when company flag / site config requires it."""

from __future__ import annotations

import frappe
from frappe import _


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	require = frappe.conf.get("automystics_require_project_on_mr")
	if not require:
		return
	project = doc.get("project") or doc.get("custom_project")
	if not project:
		frappe.throw(
			_("Project is required on Material Request (site setting automystics_require_project_on_mr)."),
			title=_("Project Required"),
		)
