# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import unittest
from types import SimpleNamespace


class TestLeadLogic(unittest.TestCase):
	def test_digits_only(self) -> None:
		from automystics_crm.lead_utils import digits_only

		self.assertEqual(digits_only("+91-98765-43210"), "919876543210")
		self.assertEqual(digits_only(""), "")

	def test_compute_lead_score(self) -> None:
		from automystics_crm.lead_utils import compute_lead_score

		doc = SimpleNamespace(
			email_id="a@b.com",
			mobile_no="9999999999",
			phone=None,
			company_name="Acme",
			qualification_status="Qualified",
			custom_estimated_value=100000,
			custom_priority="High",
			meta=SimpleNamespace(has_field=lambda n: True),
		)
		doc.get = lambda k, default=None: getattr(doc, k, default)
		score = compute_lead_score(doc)
		self.assertGreaterEqual(score, 70)
		self.assertLessEqual(score, 100)
