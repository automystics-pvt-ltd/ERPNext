# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Pure-logic tests (no live Frappe site). Override modules need a frappe stub."""

from __future__ import annotations

import sys
import types
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch


def _ensure_frappe_stub() -> MagicMock:
	if "frappe" in sys.modules and hasattr(sys.modules["frappe"], "throw"):
		return sys.modules["frappe"]  # type: ignore[return-value]
	frappe = MagicMock()
	frappe.flags = SimpleNamespace(in_install=False, in_migrate=False)
	utils = types.ModuleType("frappe.utils")
	utils.flt = float  # type: ignore[attr-defined]
	utils.getdate = lambda d: d  # type: ignore[attr-defined]
	utils.cint = int  # type: ignore[attr-defined]
	utils.today = lambda: "2026-12-03"  # type: ignore[attr-defined]
	utils.nowdate = lambda: "2026-12-03"  # type: ignore[attr-defined]
	utils.date_diff = lambda a, b: 0  # type: ignore[attr-defined]
	sys.modules["frappe"] = frappe
	sys.modules["frappe.utils"] = utils
	# Force re-import of modules that may have failed partially
	for mod in list(sys.modules):
		if mod.startswith("automystics_crm.overrides"):
			sys.modules.pop(mod, None)
	return frappe


class TestSalesStagesConstants(unittest.TestCase):
	def test_default_stages_ordered(self) -> None:
		from automystics_crm.constants import DEFAULT_SALES_STAGES

		self.assertIn("Discovery", DEFAULT_SALES_STAGES)
		self.assertIn("Closed Won", DEFAULT_SALES_STAGES)
		self.assertIn("Closed Lost", DEFAULT_SALES_STAGES)
		self.assertEqual(DEFAULT_SALES_STAGES[-2], "Closed Won")
		self.assertEqual(DEFAULT_SALES_STAGES[-1], "Closed Lost")
		self.assertEqual(len(DEFAULT_SALES_STAGES), 8)

	def test_default_opportunity_types(self) -> None:
		from automystics_crm.setup.sales_stages import DEFAULT_OPPORTUNITY_TYPES

		self.assertIn("Sales", DEFAULT_OPPORTUNITY_TYPES)
		self.assertGreaterEqual(len(DEFAULT_OPPORTUNITY_TYPES), 1)


class TestDiscountThreshold(unittest.TestCase):
	def test_threshold_constant(self) -> None:
		from automystics_crm.constants import QUOTATION_DISCOUNT_THRESHOLD_PCT

		self.assertEqual(QUOTATION_DISCOUNT_THRESHOLD_PCT, 10.0)


class TestContractDateGuard(unittest.TestCase):
	def test_end_before_start_throws(self) -> None:
		frappe = _ensure_frappe_stub()
		frappe.throw = MagicMock(side_effect=Exception("bad dates"))
		# Force reimport with stub
		sys.modules.pop("automystics_crm.overrides.contract", None)
		from automystics_crm.overrides import contract as contract_mod

		doc = SimpleNamespace(start_date="2026-06-01", end_date="2026-01-01")
		with self.assertRaises(Exception):
			contract_mod._validate_dates(doc)


class TestProjectDuplicateGuard(unittest.TestCase):
	def test_duplicate_so_blocked(self) -> None:
		frappe = _ensure_frappe_stub()
		frappe.throw = MagicMock(side_effect=Exception("dup"))
		frappe.get_all = MagicMock(return_value=["PROJ-OLD"])
		sys.modules.pop("automystics_crm.overrides.project", None)
		from automystics_crm.overrides import project as project_mod

		doc = SimpleNamespace(sales_order="SO-1", name="PROJ-NEW", status="Open")
		with self.assertRaises(Exception):
			project_mod._guard_duplicate_sales_order(doc)


class TestOpportunityLostReason(unittest.TestCase):
	def test_lost_requires_reason(self) -> None:
		frappe = _ensure_frappe_stub()
		frappe.throw = MagicMock(side_effect=Exception("need reason"))
		sys.modules.pop("automystics_crm.overrides.opportunity", None)
		from automystics_crm.overrides import opportunity as opp_mod

		doc = SimpleNamespace(
			status="Lost",
			lost_reasons=[],
			order_lost_reason="",
			get=lambda k, d=None: getattr(doc, k, d),
		)
		with self.assertRaises(Exception):
			opp_mod._require_lost_reason(doc)

	def test_open_skips_reason(self) -> None:
		_ensure_frappe_stub()
		sys.modules.pop("automystics_crm.overrides.opportunity", None)
		from automystics_crm.overrides import opportunity as opp_mod

		doc = SimpleNamespace(status="Open", lost_reasons=[], order_lost_reason="")
		opp_mod._require_lost_reason(doc)  # no throw
