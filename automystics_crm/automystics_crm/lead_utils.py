# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Pure Lead helpers (importable without a live Frappe site)."""

from __future__ import annotations

import re
from typing import Any


def digits_only(value: str | None) -> str:
	return re.sub(r"\D+", "", value or "")


def compute_lead_score(doc: Any) -> int:
	score = 0
	if getattr(doc, "email_id", None):
		score += 15
	if getattr(doc, "mobile_no", None) or getattr(doc, "phone", None):
		score += 15
	if getattr(doc, "company_name", None):
		score += 10

	estimated = 0
	get = getattr(doc, "get", None)
	meta = getattr(doc, "meta", None)
	has_field = getattr(meta, "has_field", None) if meta is not None else None
	if callable(has_field) and has_field("custom_estimated_value"):
		raw = get("custom_estimated_value") if callable(get) else getattr(doc, "custom_estimated_value", 0)
		try:
			estimated = int(float(raw or 0))
		except (TypeError, ValueError):
			estimated = 0
	elif hasattr(doc, "custom_estimated_value"):
		try:
			estimated = int(float(doc.custom_estimated_value or 0))
		except (TypeError, ValueError):
			estimated = 0
	if estimated:
		score += 20

	qs = ""
	if callable(get):
		qs = (get("qualification_status") or "").strip()
	else:
		qs = (getattr(doc, "qualification_status", None) or "").strip()
	if qs == "Qualified":
		score += 25
	elif qs == "In Process":
		score += 10

	priority = ""
	if callable(get):
		priority = (get("custom_priority") or "").strip()
	else:
		priority = (getattr(doc, "custom_priority", None) or "").strip()
	if priority == "High":
		score += 10
	elif priority == "Urgent":
		score += 15
	return min(score, 100)
