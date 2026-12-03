# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import sys
import types
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock


def _stub_frappe():
	frappe = MagicMock()
	frappe.flags = SimpleNamespace(in_install=False, in_migrate=False)
	utils = types.ModuleType("frappe.utils")
	utils.flt = float  # type: ignore[attr-defined]
	utils.getdate = lambda d: d  # type: ignore[attr-defined]
	sys.modules["frappe"] = frappe
	sys.modules["frappe.utils"] = utils
	sys.modules["frappe.model"] = types.ModuleType("frappe.model")
	docmod = types.ModuleType("frappe.model.document")

	class Document:
		pass

	docmod.Document = Document
	sys.modules["frappe.model.document"] = docmod
	for mod in list(sys.modules):
		if "resource_allocation" in mod:
			sys.modules.pop(mod, None)
	return frappe


class TestAllocationCapacity(unittest.TestCase):
	def test_over_allocation_math(self) -> None:
		frappe = _stub_frappe()
		frappe.db.exists.return_value = False
		frappe.get_all.return_value = [
			SimpleNamespace(name="A1", allocation_percentage=60, project="P1", docstatus=1)
		]
		frappe.throw = MagicMock(side_effect=Exception("over"))

		from automystics_crm.automystics_crm.doctype.resource_allocation.resource_allocation import ResourceAllocation

		doc = ResourceAllocation()
		doc.employee = "EMP-1"
		doc.project = "P2"
		doc.allocation_percentage = 50
		doc.from_date = "2026-01-01"
		doc.to_date = "2026-01-31"
		doc.name = "NEW"
		with self.assertRaises(Exception):
			doc._validate_capacity()
