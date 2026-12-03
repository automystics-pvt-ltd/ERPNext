# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Task gates — acceptance checklist, dependency types, cycle detection."""

from __future__ import annotations

import frappe
from frappe import _

from automystics_crm.task_utils import detect_dependency_cycle, normalize_dependency_type

CLOSED = {"Completed", "Cancelled", "Template"}


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	_normalize_dependency_types(doc)
	_guard_dependency_cycle(doc)
	_guard_incomplete_prerequisites(doc)
	_guard_completion_acceptance(doc)


def _normalize_dependency_types(doc) -> None:
	if not frappe.db.exists(
		"Custom Field", {"dt": "Task Depends On", "fieldname": "custom_dependency_type"}
	):
		return
	for row in doc.get("depends_on") or []:
		row.set("custom_dependency_type", normalize_dependency_type(row.get("custom_dependency_type")))


def _guard_dependency_cycle(doc) -> None:
	prereqs = [r.task for r in (doc.get("depends_on") or []) if r.task]
	if not prereqs:
		return

	probe = doc.name or f"__new_{id(doc)}"
	if probe in prereqs:
		frappe.throw(_("A task cannot depend on itself."), title=_("Invalid Dependencies"))

	filters: dict = {}
	if doc.project:
		filters["project"] = doc.project
	others = frappe.get_all(
		"Task",
		filters={**filters, "name": ["!=", doc.name or ""]},
		pluck="name",
		limit_page_length=500,
	)
	edges: dict[str, list[str]] = {}
	if others:
		rows = frappe.get_all(
			"Task Depends On",
			filters={"parent": ["in", others], "parenttype": "Task"},
			fields=["parent", "task"],
			limit_page_length=2000,
		)
		for r in rows:
			edges.setdefault(r.parent, []).append(r.task)

	cycle = detect_dependency_cycle(probe, prereqs, edges)
	if cycle and probe in cycle:
		frappe.throw(
			_("Task dependency cycle detected: {0}").format(cycle),
			title=_("Invalid Dependencies"),
		)


def _guard_incomplete_prerequisites(doc) -> None:
	if doc.status not in {"Completed", "Pending Review"}:
		return
	incomplete = []
	for row in doc.get("depends_on") or []:
		if not row.task:
			continue
		st = frappe.db.get_value("Task", row.task, "status")
		if st not in CLOSED:
			incomplete.append(f"{row.task} ({st})")
	if incomplete:
		frappe.throw(
			_("Complete prerequisite tasks first: {0}").format(", ".join(incomplete[:8])),
			title=_("Blocked by Dependencies"),
		)


def _guard_completion_acceptance(doc) -> None:
	if doc.status != "Completed":
		return
	if not doc.meta.has_field("custom_acceptance_required"):
		return
	if not doc.get("custom_acceptance_required"):
		return
	if doc.meta.has_field("custom_acceptance_done") and not doc.get("custom_acceptance_done"):
		frappe.throw(
			_("Mark Acceptance Done before completing this task."),
			title=_("Acceptance Required"),
		)
