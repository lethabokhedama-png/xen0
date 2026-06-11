"""
Xen0 (X0) — Nikto Tool Wrapper
Web server vulnerability scanner.
"""

from __future__ import annotations

import re
from typing import Any

from core.tools import BaseTool


class NiktoTool(BaseTool):
    name = "nikto"
    display_name = "Nikto"
    description = "Web server scanner detecting dangerous files, outdated software, and common misconfigurations."
    category = "web"
    requires_root = False

    def build_command(self, target: str, options: dict[str, Any]) -> list[str]:
        cmd = ["nikto", "-h", target, "-nointeractive"]

        if options.get("port"):
            cmd.extend(["-p", str(options["port"])])

        if options.get("ssl") or target.startswith("https"):
            cmd.append("-ssl")

        if options.get("tuning"):
            cmd.extend(["-Tuning", options["tuning"]])

        if options.get("plugins"):
            cmd.extend(["-Plugins", options["plugins"]])

        if options.get("proxy"):
            cmd.extend(["-useproxy", options["proxy"]])

        if options.get("auth"):
            cmd.extend(["-id", options["auth"]])

        if options.get("output"):
            cmd.extend(["-o", options["output"], "-Format", "json"])

        # Timeout per request
        cmd.extend(["-timeout", str(options.get("timeout", 10))])

        return cmd

    def parse_output(self, lines: list[str]) -> dict[str, Any]:
        findings: list[dict[str, str]] = []
        server_info: dict[str, str] = {}
        errors: list[str] = []

        for line in lines:
            stripped = line.strip()

            # Server header
            server_match = re.search(r"Server:\s+(.+)", stripped)
            if server_match:
                server_info["server"] = server_match.group(1).strip()

            # Target host / IP
            host_match = re.search(r"Target IP:\s+(.+)", stripped)
            if host_match:
                server_info["ip"] = host_match.group(1).strip()

            # Target port
            port_match = re.search(r"Target Port:\s+(\d+)", stripped)
            if port_match:
                server_info["port"] = port_match.group(1)

            # Findings (lines starting with + or OSVDB)
            finding_match = re.match(r"^\+\s+(.+)", stripped)
            if finding_match:
                text = finding_match.group(1)
                severity = "info"
                if any(k in text.lower() for k in ["critical", "dangerous", "rce", "exec"]):
                    severity = "critical"
                elif any(k in text.lower() for k in ["xss", "injection", "traversal"]):
                    severity = "high"
                elif any(k in text.lower() for k in ["outdated", "deprecated", "disclosure"]):
                    severity = "medium"

                findings.append({"finding": text, "severity": severity})

            # Errors
            if "ERROR" in stripped or "WARNING" in stripped:
                errors.append(stripped)

        severity_counts: dict[str, int] = {}
        for f in findings:
            sev = f["severity"]
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

        return {
            "server_info": server_info,
            "total_findings": len(findings),
            "findings": findings,
            "severity_breakdown": severity_counts,
            "errors": errors,
        }