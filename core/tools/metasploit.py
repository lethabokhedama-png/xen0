"""
Xen0 (X0) — Metasploit Tool Wrapper
Interface to Metasploit Framework via msfconsole and msfvenom.
"""

from __future__ import annotations

import re
from typing import Any

from core.tools import BaseTool


class MetasploitTool(BaseTool):
    name = "metasploit"
    display_name = "Metasploit"
    description = "Exploit framework interface — run modules, auxiliary scanners, and payload generation via msfconsole."
    category = "exploit"
    requires_root = False

    MODES = {"module", "auxiliary", "payload", "search"}

    def build_command(self, target: str, options: dict[str, Any]) -> list[str]:
        self.validate_options(options)
        mode = options.get("mode", "auxiliary")

        if mode == "search":
            # msfconsole search
            term = options.get("search_term", target)
            rc_script = f"search {term}; exit"
            return ["msfconsole", "-q", "-x", rc_script]

        if mode == "payload":
            return self._build_msfvenom(target, options)

        # Build an RC script for module/auxiliary execution
        module = options.get("module", "")
        if not module:
            raise ValueError("'module' option is required for metasploit module/auxiliary modes.")

        rhosts = options.get("rhosts", target)
        rport = options.get("rport", "")
        lhost = options.get("lhost", "")
        lport = options.get("lport", "4444")

        rc_lines = [
            f"use {module}",
            f"set RHOSTS {rhosts}",
        ]

        if rport:
            rc_lines.append(f"set RPORT {rport}")
        if lhost:
            rc_lines.append(f"set LHOST {lhost}")
            rc_lines.append(f"set LPORT {lport}")

        # Extra options
        for key, val in options.get("extra", {}).items():
            rc_lines.append(f"set {key.upper()} {val}")

        rc_lines.extend(["run", "exit"])
        rc_script = "; ".join(rc_lines)

        return ["msfconsole", "-q", "-x", rc_script]

    def _build_msfvenom(self, target: str, options: dict[str, Any]) -> list[str]:
        payload = options.get("payload", "linux/x64/shell_reverse_tcp")
        lhost = options.get("lhost", "127.0.0.1")
        lport = options.get("lport", "4444")
        fmt = options.get("format", "elf")
        output = options.get("output", f"/tmp/x0_payload.{fmt}")

        return [
            "msfvenom",
            "-p", payload,
            f"LHOST={lhost}",
            f"LPORT={lport}",
            "-f", fmt,
            "-o", output,
        ]

    def parse_output(self, lines: list[str]) -> dict[str, Any]:
        modules_found: list[dict[str, str]] = []
        sessions: list[str] = []
        findings: list[str] = []
        errors: list[str] = []

        for line in lines:
            stripped = line.strip()

            # Module search results
            mod_match = re.match(
                r"(\d+)\s+(exploit|auxiliary|post|payload|encoder|nop)\S*\s+(\S+)\s+(.+)",
                stripped,
            )
            if mod_match:
                modules_found.append({
                    "rank": mod_match.group(1),
                    "type": mod_match.group(2),
                    "name": mod_match.group(3),
                    "description": mod_match.group(4).strip(),
                })

            # Session opened
            if "Meterpreter session" in stripped or "Command shell session" in stripped:
                sessions.append(stripped)

            # Vulnerability confirmed
            if "[+]" in stripped:
                findings.append(stripped)

            # Errors
            if "[-]" in stripped or "Error" in stripped:
                errors.append(stripped)

        return {
            "modules_found": modules_found,
            "sessions_opened": sessions,
            "positive_findings": findings,
            "errors": errors,
        }

    def validate_options(self, options: dict[str, Any]) -> None:
        if "mode" in options and options["mode"] not in self.MODES:
            raise ValueError(f"Mode must be one of {self.MODES}, got '{options['mode']}'")