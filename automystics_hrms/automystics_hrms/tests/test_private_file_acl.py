# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.tests.utils import FrappeTestCase


class TestPrivateFileACL(FrappeTestCase):
	def test_private_file_is_not_public(self):
		file_doc = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": "acl_probe.txt",
				"content": "secret",
				"is_private": 1,
			}
		).insert(ignore_permissions=True)
		self.addCleanup(lambda: frappe.delete_doc("File", file_doc.name, force=1, ignore_permissions=True))
		self.assertTrue(file_doc.is_private)
		self.assertIn("/private/files/", file_doc.file_url or "")
