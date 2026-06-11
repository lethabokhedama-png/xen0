"""
Xen0 (X0) — Base Tool
Abstract base class for all tool wrappers.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseTool(ABC):
    """
    Every tool wrapper must implement this interface.
    The engine calls build_command() to get the subprocess args,
    and parse_output() to structure raw stdout lines into results.
    """

    name: str
    display_name: str
    description: str
    category: str  # recon | web | api | network | exploit
    requires_root: bool = False

    @abstractmethod
    def build_command(self, target: str, options: dict[str, Any]) -> list[str]:
        """Return the full subprocess command as a list of strings."""
        ...

    @abstractmethod
    def parse_output(self, lines: list[str]) -> dict[str, Any]:
        """Parse raw stdout lines into a structured result dict."""
        ...

    def validate_options(self, options: dict[str, Any]) -> None:
        """
        Optionally override to validate options before execution.
        Raise ValueError with a clear message on invalid input.
        """
        pass

    def info(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "display_name": self.display_name,
            "description": self.description,
            "category": self.category,
            "requires_root": self.requires_root,
        }