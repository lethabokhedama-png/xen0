"""
Xen0 (X0) — Gobuster Tool Wrapper
Directory, DNS, and vhost brute-forcing.
"""

from __future__ import annotations

import re
from typing import Any

from core.tools import BaseTool

DEFAULT_WORDLIST = "/usr/share/seclists/Discovery/Web-Content/common.txt"
DEFAULT_DNS_WORDLIST = "/usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt"


class GobusterTool(BaseTool):
    name = "gobuster"
    display_name = "Gobuster"
    description = "Directory/file brute-forcing, DNS subdomain enumeration, and vhost discovery."
    category = "recon"
    requires_root = False

    MODES = {"dir", "dns", "vhost", "fuzz"}

    def build_command(self, target: str, options: dict[str, Any]) -> list[str]:
        self.validate_options(options)
        mode = options.get("mode", "dir")

        if mode == "dns":
            wordlist = options.get("wordlist", DEFAULT_DNS_WORDLIST)
        else:
            wordlist = options.get("wordlist", DEFAULT_WORDLIST)

        cmd = [
            "gobuster", mode,
            "-u" if mode != "dns" else "-d", target,
            "-w", wordlist,
            "-t", str(options.get("threads", 30)),
            "--no-color",
        ]

        if mode == "dir":
            if options.get("extensions"):
                cmd.extend(["-x", options["extensions"]])
            if options.get("status_codes"):
                cmd.extend(["-s", options["status_codes"]])
            if options.get("follow_redirect"):
                cmd.append("-r")
            if options.get("expanded"):
                cmd.append("-e")

        if mode == "dns":
            if options.get("show_ips"):
                cmd.append("-i")
            if options.get("wildcard"):
                cmd.append("--wildcard")

        if options.get("proxy"):
            cmd.extend(["--proxy", options["proxy"]])

        if options.get("headers"):
            for h in options["headers"]:
                cmd.extend(["-H", h])

        if options.get("timeout"):
            cmd.extend(["--timeout", f"{options['timeout']}s"])

        return cmd

    def parse_output(self, lines: list[str]) -> dict[str, Any]:
        results: list[dict[str, Any]] = []
        errors: list[str] = []
        mode_detected = "dir"

        for line in lines:
            stripped = line.strip()

            if not stripped or stripped.startswith("=") or stripped.startswith("Gobuster"):
                continue

            if "Error:" in stripped or "[-]" in stripped:
                errors.append(stripped)
                continue

            # Dir mode: /path (Status: 200) [Size: 1234]
            dir_match = re.match(
                r"(/\S*)\s+\(Status:\s*(\d+)\)(?:\s+\[Size:\s*(\d+)\])?(?:\s+\[--> (.+?)\])?",
                stripped,
            )
            if dir_match:
                mode_detected = "dir"
                results.append({
                    "path": dir_match.group(1),
                    "status": int(dir_match.group(2)),
                    "size": int(dir_match.group(3)) if dir_match.group(3) else None,
                    "redirect": dir_match.group(4),
                })
                continue

            # DNS mode: Found: subdomain.target.com
            dns_match = re.match(r"Found:\s+(.+)", stripped)
            if dns_match:
                mode_detected = "dns"
                entry = {"subdomain": dns_match.group(1).strip()}
                ip_match = re.search(r"\[(.+?)\]", stripped)
                if ip_match:
                    entry["ips"] = ip_match.group(1).split(", ")
                results.append(entry)

        return {
            "mode": mode_detected,
            "total_found": len(results),
            "results": results,
            "errors": errors,
        }

    def validate_options(self, options: dict[str, Any]) -> None:
        if "mode" in options and options["mode"] not in self.MODES:
            raise ValueError(f"Mode must be one of {self.MODES}, got '{options['mode']}'")