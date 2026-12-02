# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import now_datetime, today

from automystics_hrms.overrides.employee_checkin import _haversine_m
from automystics_hrms.overrides.payroll_entry import validate as validate_payroll_entry
from automystics_hrms.setup.seed import run as seed_run


class TestAutomysticsHRMS(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.seed = seed_run()
		cls.employee = cls.seed["employees"][0]

	def test_haversine_same_point(self):
		self.assertEqual(_haversine_m(12.97, 77.59, 12.97, 77.59), 0)

	def test_geofence_blocks_remote_checkin(self):
		if not frappe.db.exists("Employee Location Consent", {"employee": self.employee, "docstatus": 1}):
			consent = frappe.get_doc(
				{
					"doctype": "Employee Location Consent",
					"employee": self.employee,
					"consent_given": 1,
					"purpose": "test",
				}
			)
			consent.insert()
			consent.submit()

		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc(
				{
					"doctype": "Employee Checkin",
					"employee": self.employee,
					"log_type": "IN",
					"time": now_datetime(),
					"latitude": 28.6139,
					"longitude": 77.2090,
				}
			).insert()

	def test_payroll_overlap_guard(self):
		company = self.seed["company"]
		first = frappe.get_doc(
			{
				"doctype": "Payroll Entry",
				"company": company,
				"posting_date": today(),
				"payroll_frequency": "Monthly",
				"start_date": today(),
				"end_date": today(),
			}
		)
		# Insert as submitted-like row for existence check via flags when fields require more setup
		first.flags.ignore_mandatory = True
		first.insert()
		frappe.db.set_value("Payroll Entry", first.name, "docstatus", 1)

		second = frappe.get_doc(
			{
				"doctype": "Payroll Entry",
				"company": company,
				"posting_date": today(),
				"payroll_frequency": "Monthly",
				"start_date": today(),
				"end_date": today(),
			}
		)
		with self.assertRaises(frappe.ValidationError):
			validate_payroll_entry(second)
