# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Ensure payroll payable/expense accounts and salary component mappings."""

from __future__ import annotations

import frappe


def ensure_payroll_accounts(company: str) -> dict[str, str]:
	payable = _ensure_account(company, "Payroll Payable", "Payable", "Liability")
	expense = _ensure_account(company, "Salary", "Expense Account", "Expense")
	frappe.db.set_value("Company", company, "default_payroll_payable_account", payable)
	for component, account in (
		("Basic", expense),
		("HRA", expense),
		("Provident Fund", payable),
	):
		if not frappe.db.exists("Salary Component", component):
			continue
		doc = frappe.get_doc("Salary Component", component)
		found = False
		for row in doc.accounts or []:
			if row.company == company:
				row.account = account
				found = True
		if not found:
			doc.append("accounts", {"company": company, "account": account})
		doc.save(ignore_permissions=True)
	return {"payroll_payable_account": payable, "salary_expense_account": expense}


def _ensure_account(company: str, account_name: str, account_type: str, root_type: str) -> str:
	existing = frappe.db.get_value(
		"Account", {"company": company, "account_name": account_name, "is_group": 0}
	)
	if existing:
		return existing
	parent = frappe.db.get_value(
		"Account", {"company": company, "root_type": root_type, "is_group": 1}, "name"
	)
	doc = frappe.get_doc(
		{
			"doctype": "Account",
			"account_name": account_name,
			"company": company,
			"parent_account": parent,
			"account_type": account_type,
			"account_currency": frappe.get_cached_value("Company", company, "default_currency"),
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name
