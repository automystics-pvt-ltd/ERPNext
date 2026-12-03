# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Seed Project Types + industry Project Template packs (idempotent)."""

from __future__ import annotations

import frappe

# subject, start_offset_days, duration_days, is_milestone, acceptance_required, depends_on_subjects
TEMPLATE_PACKS: dict[str, list[tuple]] = {
	"IT Services": [
		("Kickoff & Requirements", 0, 3, 1, 0, []),
		("Solution Design", 3, 5, 0, 0, ["Kickoff & Requirements"]),
		("Implementation", 8, 10, 0, 0, ["Solution Design"]),
		("UAT / Acceptance", 18, 5, 1, 1, ["Implementation"]),
		("Go-Live", 23, 2, 1, 1, ["UAT / Acceptance"]),
		("Handover & Closure", 25, 3, 1, 1, ["Go-Live"]),
	],
	"Networking": [
		("Site Survey", 0, 3, 1, 0, []),
		("Network Design", 3, 5, 0, 0, ["Site Survey"]),
		("Procurement", 5, 7, 0, 0, ["Network Design"]),
		("Installation & Cabling", 12, 8, 0, 0, ["Procurement"]),
		("Configuration & Testing", 20, 5, 0, 0, ["Installation & Cabling"]),
		("Commissioning", 25, 3, 1, 1, ["Configuration & Testing"]),
	],
	"CCTV": [
		("Site Assessment", 0, 2, 1, 0, []),
		("Camera Layout Design", 2, 4, 0, 0, ["Site Assessment"]),
		("Hardware Procurement", 4, 7, 0, 0, ["Camera Layout Design"]),
		("Installation", 11, 6, 0, 0, ["Hardware Procurement"]),
		("NVR Config & Testing", 17, 4, 0, 0, ["Installation"]),
		("Customer Training & Sign-off", 21, 2, 1, 1, ["NVR Config & Testing"]),
	],
	"Solar EPC": [
		("Feasibility & Load Study", 0, 5, 1, 0, []),
		("Engineering Design", 5, 8, 0, 0, ["Feasibility & Load Study"]),
		("Approvals & Permits", 8, 10, 0, 0, ["Engineering Design"]),
		("Procurement", 10, 12, 0, 0, ["Engineering Design"]),
		("Installation", 22, 10, 0, 0, ["Procurement", "Approvals & Permits"]),
		("Commissioning & Handover", 32, 5, 1, 1, ["Installation"]),
	],
}

TEMPLATE_NAME_PREFIX = "Automystics — "


def ensure_project_templates() -> list[str]:
	if not frappe.db.exists("DocType", "Project Template"):
		return []
	created: list[str] = []
	for project_type, tasks in TEMPLATE_PACKS.items():
		_ensure_project_type(project_type)
		name = f"{TEMPLATE_NAME_PREFIX}{project_type}"
		if frappe.db.exists("Project Template", name):
			continue
		task_docs = _ensure_template_tasks(project_type, tasks)
		doc = frappe.get_doc(
			{
				"doctype": "Project Template",
				"project_type": project_type,
				"tasks": [{"task": t.name} for t in task_docs],
			}
		)
		doc.insert(ignore_permissions=True, set_name=name)
		created.append(name)
	return created


def _ensure_project_type(name: str) -> None:
	if not frappe.db.exists("DocType", "Project Type"):
		return
	if frappe.db.exists("Project Type", name):
		return
	frappe.get_doc(
		{
			"doctype": "Project Type",
			"project_type": name,
			"description": f"Automystics industry pack: {name}",
		}
	).insert(ignore_permissions=True)


def _ensure_template_tasks(project_type: str, specs: list[tuple]) -> list:
	"""Create is_template=1 Task rows keyed by subject; wire depends_on after all exist."""
	by_subject: dict[str, object] = {}
	for subject, start, duration, is_milestone, acceptance_required, _deps in specs:
		key_subject = f"[{project_type}] {subject}"
		existing = frappe.db.get_value(
			"Task",
			{"subject": key_subject, "is_template": 1},
			"name",
		)
		if existing:
			by_subject[subject] = frappe.get_doc("Task", existing)
			continue
		payload = {
			"doctype": "Task",
			"subject": key_subject,
			"is_template": 1,
			"status": "Template",
			"start": start,
			"duration": duration,
			"is_milestone": 1 if is_milestone else 0,
			"priority": "Medium",
			"description": f"Template task for {project_type}: {subject}",
		}
		doc = frappe.get_doc(payload)
		doc.insert(ignore_permissions=True)
		# Acceptance CF may exist after ensure_task_custom_fields in same migrate
		if acceptance_required and doc.meta.has_field("custom_acceptance_required"):
			doc.db_set("custom_acceptance_required", 1, update_modified=False)
		if is_milestone and doc.meta.has_field("custom_acceptance_criteria") and acceptance_required:
			doc.db_set(
				"custom_acceptance_criteria",
				f"Customer sign-off for {subject}",
				update_modified=False,
			)
		by_subject[subject] = doc

	# Wire depends_on (template → template)
	for subject, _s, _d, _m, _a, deps in specs:
		doc = by_subject[subject]
		doc.reload()
		wanted = []
		for dep_subject in deps:
			dep = by_subject.get(dep_subject)
			if dep:
				wanted.append(dep.name)
		existing_deps = {r.task for r in (doc.get("depends_on") or [])}
		changed = False
		for task_name in wanted:
			if task_name in existing_deps:
				continue
			row = {"task": task_name}
			if doc.meta.get_field("depends_on"):
				# CF on child may exist
				pass
			doc.append("depends_on", row)
			changed = True
		if changed:
			# Set dependency types after append if CF present
			for row in doc.depends_on:
				if row.meta and row.meta.has_field("custom_dependency_type") and not row.get(
					"custom_dependency_type"
				):
					row.custom_dependency_type = "FS"
			doc.save(ignore_permissions=True)

	return [by_subject[s[0]] for s in specs]
