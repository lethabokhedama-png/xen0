"""
Xen0 (X0) — Nmap Tool Wrapper
Network discovery and port scanning.
"""

from __future__ import annotations

import re
from typing import Any

from core.tools import BaseTool


class NmapTool(BaseTool):
    name = "nmap"
    display_name = "Nmap"
    description = "Network discovery, port scanning, service/version detection, and OS fingerprinting."
    category = "network"
    requires_root = False

    # Preset scan profiles
    PROFILES = {
        "quick": ["-T4", "-F"],
        "full": ["-T4", "-p-"],
        "service": ["-T4", "-sV", "-sC"],
        "stealth": ["-sS", "-T2"],
        "udp": ["-sU", "-T4", "--top-ports", "100"],
        "vuln": ["-T4", "--script", "vuln"],
        "os": ["-T4", "-O"],
    }

    def build_command(self, target: str, options: dict[str, Any]) -> list[str]:
        self.validate_options(options)
        cmd = ["nmap"]

        profile = options.get("profile", "service")
        cmd.extend(self.PROFILES.get(profile, self.PROFILES["service"]))

        if options.get("ports"):
            cmd.extend(["-p", str(options["ports"])])

        if options.get("scripts"):
            cmd.extend(["--script", options["scripts"]])

        if options.get("output_xml"):
            cmd.extend(["-oX", options["output_xml"]])

        cmd.extend(["-oN", "-"])  # always stream normal output
        cmd.append(target)
        return cmd

    def parse_output(self, lines: list[str]) -> dict[str, Any]:
        ports: list[dict[str, str]] = []
        host_info: dict[str, str] = {}
        os_info: list[str] = []

        for line in lines:
            # Open ports
            port_match = re.match(
                r"^(\d+)/(tcp|udp)\s+(open\S*)\s+(\S+)\s*(.*)?$", line.strip()
            )
            if port_match:
                ports.append({
                    "port": port_match.group(1),
                    "protocol": port_match.group(2),
                    "state": port_match.group(3),
                    "service": port_match.group(4),
                    "version": port_match.group(5).strip(),
                })

            # Host status
            if "Nmap scan report for" in line:
                host_info["host"] = line.split("for")[-1].strip()

            if "Host is up" in line:
                latency = re.search(r"\(([\d.]+s)\)", line)
                host_info["latency"] = latency.group(1) if latency else "unknown"

            # OS detection
            if "OS details:" in line or "Running:" in line:
                os_info.append(line.strip())

        return {
            "host": host_info,
            "open_ports": ports,
            "os_detection": os_info,
            "total_open": len(ports),
        }

    def validate_options(self, options: dict[str, Any]) -> None:
        if "profile" in options and options["profile"] not in self.PROFILES:
            raise ValueError(
                f"Invalid profile '{options['profile']}'. Choose from: {list(self.PROFILES)}"
            )