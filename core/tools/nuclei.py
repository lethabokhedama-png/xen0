"""
Xen0 (X0) — Nuclei Tool Wrapper
Template-based vulnerability scanner by ProjectDiscovery.
"""

from __future__ import annotations

import json
import re
from typing import Any

from core.tools import BaseTool


class NucleiTool(BaseTool):
    name = "nuclei"
    display_name = "Nuclei"
    description = "Fast template-based vulnerability scanner covering CVEs, misconfigs, exposed panels, and more."
    category = "web"
    requires_root = False

    SEVERITIES = {"info", "low", "medium", "high", "critical"}

    def build_command(self, target: str, options: dict[str, Any]) -> list[str]:
        self.validate_options(options)
        cmd = ["nuclei", "-u", target, "-j", "-silent"]

        if options.get("templates"):
            cmd.extend(["-t", options["templates"]])

        if options.get("severity"):
            cmd.extend(["-severity", options["severity"]])

        if options.get("tags"):
            cmd.extend(["-tags", options["tags"]])

        if options.get("exclude_tags"):
            cmd.extend(["-etags", options["exclude_tags"]])

        if options.get("rate_limit"):
            cmd.extend(["-rl", str(options["rate_limit"])])
        else:
            cmd.extend(["-rl", "100"])

        if options.get("concurrency"):
            cmd.extend(["-c", str(options["concurrency"])])
        else:
            cmd.extend(["-c", "25"])

        if options.get("proxy"):
            cmd.extend(["-proxy", options["proxy"]])

        if options.get("update_templates"):
            cmd.append("-update-templates")

        return cmd

    def parse_output(self, lines: list[str]) -> dict[str, Any]:
        findings: list[dict[str, Any]] = []
        severity_counts: dict[str, int] = {s: 0 for s in self.SEVERITIES}

        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue

            # Try JSON output first (nuclei -j)
            try:
                data = json.loads(stripped)
                severity = data.get("info", {}).get("severity", "info").lower()
                finding = {
                    "template_id": data.get("template-id", "unknown"),
                    "name": data.get("info", {}).get("name", "Unknown"),
                    "severity": severity,
                    "matched_url": data.get("matched-at", ""),
                    "type": data.get("type", ""),
                    "tags": data.get("info", {}).get("tags", []),
                    "description": data.get("info", {}).get("description", ""),
                    "cvss_score": data.get("info", {}).get("classification", {}).get("cvss-score"),
                    "cve_id": data.get("info", {}).get("classification", {}).get("cve-id", []),
                }
                findings.append(finding)
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
                continue
            except (json.JSONDecodeError, KeyError):
                pass

            # Fallback: plain text parsing
            match = re.search(
                r"\[(.+?)\]\s+\[(.+?)\]\s+\[(.+?)\]\s+(.+)", stripped
            )
            if match:
                severity = match.group(3).lower()
                findings.append({
                    "template_id": match.group(1),
                    "type": match.group(2),
                    "severity": severity,
                    "matched_url": match.group(4).strip(),
                })
                severity_counts[severity] = severity_counts.get(severity, 0) + 1

        return {
            "total_findings": len(findings),
            "findings": findings,
            "severity_breakdown": severity_counts,
        }

    def validate_options(self, options: dict[str, Any]) -> None:
        if "severity" in options:
            sevs = {s.strip() for s in options["severity"].split(",")}
            invalid = sevs - self.SEVERITIES
            if invalid:
                raise ValueError(f"Invalid severities: {invalid}. Choose from: {self.SEVERITIES}")