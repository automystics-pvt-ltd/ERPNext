# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Pure Task dependency helpers (no live Frappe site required for unit tests)."""

from __future__ import annotations

from typing import Iterable

DEPENDENCY_TYPES = ("FS", "SS", "FF", "SF")


def detect_dependency_cycle(
	task_name: str,
	depends_on: Iterable[str],
	edges: dict[str, list[str]],
) -> str | None:
	"""Return a cycle path string if adding depends_on for task_name would cycle.

	`edges` maps task → list of prerequisite task names (already stored).
	`depends_on` is the proposed prerequisite list for `task_name`.
	"""
	if not task_name:
		return None

	proposed = {*(depends_on or [])}
	proposed.discard(task_name)
	if task_name in (depends_on or []):
		return f"{task_name} → {task_name}"

	# Build adjacency including the proposed edges for this task.
	graph: dict[str, list[str]] = {k: list(v) for k, v in edges.items()}
	graph[task_name] = sorted(proposed)

	visited: set[str] = set()
	stack: set[str] = set()
	path: list[str] = []

	def dfs(node: str) -> str | None:
		if node in stack:
			# cycle
			if node in path:
				i = path.index(node)
				return " → ".join(path[i:] + [node])
			return f"{node} ↔ …"
		if node in visited:
			return None
		visited.add(node)
		stack.add(node)
		path.append(node)
		for nxt in graph.get(node, []):
			hit = dfs(nxt)
			if hit:
				return hit
		path.pop()
		stack.remove(node)
		return None

	return dfs(task_name)


def normalize_dependency_type(value: str | None) -> str:
	v = (value or "FS").strip().upper()
	return v if v in DEPENDENCY_TYPES else "FS"
