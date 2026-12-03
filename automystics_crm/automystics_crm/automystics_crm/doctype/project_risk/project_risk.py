# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

from frappe.model.document import Document

_SCORE = {"Low": 1, "Medium": 2, "High": 3}


class ProjectRisk(Document):
	def validate(self) -> None:
		p = _SCORE.get(self.probability or "Medium", 2)
		i = _SCORE.get(self.impact or "Medium", 2)
		self.risk_score = p * i
