# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Automated gap-validation suite: APIs, permissions, workflows, ESS contracts."""

from __future__ import annotations

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, now_datetime, nowdate, today


class TestHRMSGapValidation(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")

	def test_required_doctypes_exist(self):
		for dt in [
			"Employee",
			"Employee Checkin",
			"Attendance",
			"Leave Application",
			"Salary Slip",
			"Payroll Entry",
			"Employee Login History",
			"Attendance Correction Request",
			"Authorised Work Location",
		]:
			self.assertTrue(frappe.db.exists("DocType", dt), dt)

	def test_workflows_active(self):
		from automystics_hrms.setup.workflows import ensure_workflows

		ensure_workflows()
		for name in (
			"Leave Application Approval",
			"Attendance Correction Approval",
			"Expense Claim Approval",
			"Payroll Entry Approval",
		):
			self.assertTrue(frappe.db.exists("Workflow", name), name)
			self.assertEqual(frappe.db.get_value("Workflow", name, "is_active"), 1)

	def test_enterprise_doctypes_exist(self):
		for dt in [
			"Company Policy",
			"Policy Acknowledgement",
			"Approval Delegation",
			"HR Integration Registry",
			"Data Retention Policy",
		]:
			self.assertTrue(frappe.db.exists("DocType", dt), dt)

	def test_attendance_exceptions_report(self):
		from automystics_hrms.automystics_hrms.report.attendance_exceptions.attendance_exceptions import (
			execute,
		)

		columns, data = execute({"from_date": today(), "to_date": today()})
		self.assertTrue(columns)
		self.assertIsInstance(data, list)

	def test_ops_status_permission(self):
		frappe.set_user("Guest")
		from automystics_hrms.api import ops

		with self.assertRaises(Exception):
			ops.get_ops_status()

	def test_login_does_not_create_checkin(self):
		before = frappe.db.count("Employee Checkin")
		from automystics_hrms.auth import on_session_creation

		on_session_creation()
		after = frappe.db.count("Employee Checkin")
		self.assertEqual(before, after)

	def test_ess_context_requires_login(self):
		frappe.set_user("Guest")
		from automystics_hrms.api import ess

		with self.assertRaises(frappe.AuthenticationError):
			ess.get_context()

	def test_persona_dashboard_admin(self):
		frappe.set_user("Administrator")
		from automystics_hrms.api.persona import get_dashboard

		data = get_dashboard()
		self.assertEqual(data["persona"], "Super Admin")
		self.assertTrue(data["kpis"])
		self.assertTrue(data["nav"])

	def test_duplicate_payroll_guard_hook_registered(self):
		hooks = frappe.get_hooks("doc_events") or {}
		pe = hooks.get("Payroll Entry") or {}
		self.assertTrue(pe.get("validate"))
