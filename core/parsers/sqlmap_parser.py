"""
Xen0 (X0) -- Sqlmap Standalone Parser
Delegates to the tool wrapper's parse_output method.
Useful for offline/re-parsing stored output files.
"""
from __future__ import annotations
from typing import Any
from core.tools.sqlmap import SqlmapTool


class SqlmapParser:
    """Standalone parser for sqlmap output."""

    def __init__(self) -> None:
        self._tool = SqlmapTool()

    def parse(self, lines: list[str]) -> dict[str, Any]:
        return self._tool.parse_output(lines)

    def parse_file(self, path: str) -> dict[str, Any]:
        with open(path) as f:
            lines = f.read().splitlines()
        return self.parse(lines)