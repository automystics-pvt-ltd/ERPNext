# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Ensure Employee Checkin custom fields exist after migrate (idempotent)."""

from __future__ import annotations


def execute() -> None:
	from automystics_hrms.install import ensure_checkin_custom_fields

	ensure_checkin_custom_fields()
