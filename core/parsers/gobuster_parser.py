"""
Xen0 (X0) -- Gobuster Standalone Parser
Delegates to the tool wrapper's parse_output method.
Useful for offline/re-parsing stored output files.
"""
from __future__ import annotations
from typing import Any
from core.tools.gobuster import GobusterTool


class GobusterParser:
    """Standalone parser for gobuster output."""

    def __init__(self) -> None:
        self._tool = GobusterTool()

    def parse(self, lines: list[str]) -> dict[str, Any]:
        return self._tool.parse_output(lines)

    def parse_file(self, path: str) -> dict[str, Any]:
        with open(path) as f:
            lines = f.read().splitlines()
        return self.parse(lines)