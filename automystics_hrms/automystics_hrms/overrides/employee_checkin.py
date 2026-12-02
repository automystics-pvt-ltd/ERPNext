# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import math

import frappe
from frappe import _
from frappe.utils import getdate, nowdate


def validate(doc, method=None) -> None:
	"""Enforce location consent + geofence when latitude/longitude are supplied."""
	latitude = getattr(doc, "latitude", None)
	longitude = getattr(doc, "longitude", None)
	if latitude in (None, "") or longitude in (None, ""):
		return

	_assert_consent(doc.employee)
	_assert_within_authorised_location(doc.employee, float(latitude), float(longitude))


def _assert_consent(employee: str) -> None:
	consent = frappe.db.exists(
		"Employee Location Consent",
		{
			"employee": employee,
			"docstatus": 1,
			"consent_given": 1,
		},
	)
	if not consent:
		frappe.throw(
			_("Location check-in requires a submitted Employee Location Consent."),
			title=_("Consent Required"),
		)
	valid_upto = frappe.db.get_value("Employee Location Consent", consent, "valid_upto")
	if valid_upto and getdate(valid_upto) < getdate(nowdate()):
		frappe.throw(_("Location consent has expired. Please renew consent."))


def _assert_within_authorised_location(employee: str, lat: float, lon: float) -> None:
	company = frappe.db.get_value("Employee", employee, "company")
	locations = frappe.get_all(
		"Authorised Work Location",
		filters={"company": company, "is_active": 1},
		fields=["name", "latitude", "longitude", "radius_meters", "location_name"],
	)
	if not locations:
		return

	for loc in locations:
		distance = _haversine_m(lat, lon, float(loc.latitude), float(loc.longitude))
		if distance <= float(loc.radius_meters or 0):
			return

	frappe.throw(
		_("Check-in location is outside all authorised work locations for {0}.").format(company),
		title=_("Outside Geofence"),
	)


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
	radius = 6371000.0
	phi1, phi2 = math.radians(lat1), math.radians(lat2)
	d_phi = math.radians(lat2 - lat1)
	d_lambda = math.radians(lon2 - lon1)
	a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
	return 2 * radius * math.asin(math.sqrt(a))
