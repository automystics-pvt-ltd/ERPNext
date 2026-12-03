# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import unittest

from automystics_crm.task_utils import DEPENDENCY_TYPES, detect_dependency_cycle, normalize_dependency_type


class TestDependencyTypes(unittest.TestCase):
	def test_normalize(self) -> None:
		self.assertEqual(normalize_dependency_type(None), "FS")
		self.assertEqual(normalize_dependency_type("ss"), "SS")
		self.assertEqual(normalize_dependency_type("xx"), "FS")
		self.assertEqual(set(DEPENDENCY_TYPES), {"FS", "SS", "FF", "SF"})


class TestCycleDetection(unittest.TestCase):
	def test_self_dependency(self) -> None:
		cycle = detect_dependency_cycle("A", ["A"], {})
		self.assertIsNotNone(cycle)

	def test_simple_cycle(self) -> None:
		edges = {"B": ["A"]}
		cycle = detect_dependency_cycle("A", ["B"], edges)
		self.assertIsNotNone(cycle)
		self.assertIn("A", cycle)

	def test_no_cycle(self) -> None:
		edges = {"B": ["C"], "C": []}
		cycle = detect_dependency_cycle("A", ["B"], edges)
		self.assertIsNone(cycle)

	def test_longer_cycle(self) -> None:
		edges = {"B": ["C"], "C": ["A"]}
		cycle = detect_dependency_cycle("A", ["B"], edges)
		self.assertIsNotNone(cycle)
