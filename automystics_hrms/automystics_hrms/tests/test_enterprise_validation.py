# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Enterprise gap validation: payroll math, security, policies, delegation."""

from __future__ import annotations

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, flt, nowdate


class TestEnterpriseValidation(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")

	def test_payroll_slip_math_reconciles(self):
		slips = frappe.get_all(
			"Salary Slip",
			filters={"docstatus": 1},
			fields=["name", "gross_pay", "net_pay", "total_deduction"],
			limit=5,
		)
		self.assertTrue(slips, "Need at least one submitted salary slip")
		for s in slips:
			doc = frappe.get_doc("Salary Slip", s.name)
			earn = sum(flt(e.amount) for e in doc.earnings)
			ded = sum(flt(d.amount) for d in doc.deductions)
			self.assertAlmostEqual(earn, flt(doc.gross_pay), places=2, msg=doc.name)
			self.assertAlmostEqual(ded, flt(doc.total_deduction), places=2, msg=doc.name)
			self.assertAlmostEqual(
				flt(doc.gross_pay) - flt(doc.total_deduction),
				flt(doc.net_pay),
				places=2,
				msg=doc.name,
			)

	def test_payroll_accounting_totals(self):
		slip = frappe.get_all(
			"Salary Slip",
			filters={"docstatus": 1},
			fields=["name", "gross_pay", "net_pay", "payroll_entry"],
			limit=1,
		)
		self.assertTrue(slip)
		slip = slip[0]
		jes = frappe.get_all(
			"Journal Entry",
			filters={"docstatus": 1},
			fields=["name", "total_debit", "total_credit", "user_remark"],
			order_by="creation asc",
			limit=10,
		)
		# Accrual should match gross; payment should match net (seeded demo)
		debits = [flt(j.total_debit) for j in jes]
		self.assertIn(flt(slip.gross_pay), debits)
		self.assertIn(flt(slip.net_pay), debits)
		for j in jes:
			self.assertAlmostEqual(flt(j.total_debit), flt(j.total_credit), places=2)

	def test_employee_cannot_create_payroll_entry(self):
		user = "asha.verma@automystics.com"
		if not frappe.db.exists("User", user):
			self.skipTest("demo employee user missing")
		frappe.set_user(user)
		self.assertFalse(frappe.has_permission("Payroll Entry", "create"))

	def test_employee_salary_slip_scoped(self):
		user = "asha.verma@automystics.com"
		if not frappe.db.exists("User", user):
			self.skipTest("demo employee user missing")
		frappe.set_user(user)
		self.assertTrue(frappe.has_permission("Salary Slip", "read"))
		self.assertFalse(frappe.has_permission("Salary Slip", "create"))

	def test_enterprise_seed_idempotent(self):
		from automystics_hrms.setup.enterprise import ensure_enterprise_foundations

		a = ensure_enterprise_foundations()
		b = ensure_enterprise_foundations()
		self.assertIsInstance(a, dict)
		self.assertIsInstance(b, dict)
		self.assertTrue(frappe.db.exists("Company Policy", "Code of Conduct"))
		self.assertTrue(frappe.db.exists("HR Integration Registry", "ERPNext Accounting"))

	def test_delegation_rejects_same_user(self):
		doc = frappe.get_doc(
			{
				"doctype": "Approval Delegation",
				"delegator": "Administrator",
				"delegate": "Administrator",
				"from_date": nowdate(),
				"to_date": add_days(nowdate(), 7),
				"reason": "test",
			}
		)
		with self.assertRaises(frappe.ValidationError):
			doc.insert()
