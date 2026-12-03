# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import unittest


class TestAutomysticsCrmScaffold(unittest.TestCase):
	def test_version_and_roles_constants(self) -> None:
		import automystics_crm
		from automystics_crm.constants import CUSTOM_ROLES, ROLE_PROFILES

		self.assertEqual(automystics_crm.__version__, "0.0.1")
		self.assertIn("CRM Admin", CUSTOM_ROLES)
		self.assertIn("Project Director", CUSTOM_ROLES)
		self.assertIn("Finance Manager", CUSTOM_ROLES)
		self.assertIn("Automystics CRM Admin", ROLE_PROFILES)
		self.assertIn("Sales Manager", ROLE_PROFILES["Automystics CRM Admin"])
		self.assertIn("Lead", hooks_doc_events_keys())


def hooks_doc_events_keys() -> list[str]:
	from automystics_crm import hooks

	return list(hooks.doc_events.keys())


class TestAutomysticsCrmHooksPipeline(unittest.TestCase):
	def test_pipeline_doc_events(self) -> None:
		from automystics_crm import hooks

		for dt in (
			"Opportunity",
			"Quotation",
			"Contract",
			"Project",
			"Task",
			"Sales Order",
			"Timesheet",
			"Issue",
		):
			self.assertIn(dt, hooks.doc_events)

	def test_hooks_required_apps(self) -> None:
		from automystics_crm import hooks

		self.assertEqual(hooks.app_name, "automystics_crm")
		self.assertIn("erpnext", hooks.required_apps)
		self.assertNotIn("hrms", hooks.required_apps)
		self.assertNotIn("crm", hooks.required_apps)
		self.assertNotIn("helpdesk", hooks.required_apps)
