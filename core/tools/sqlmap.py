"""
Xen0 (X0) — SQLMap Tool Wrapper
Automated SQL injection detection and exploitation.
"""

from __future__ import annotations

import re
from typing import Any

from core.tools import BaseTool


class SqlmapTool(BaseTool):
    name = "sqlmap"
    display_name = "SQLMap"
    description = "Automated SQL injection discovery and database fingerprinting."
    category = "web"
    requires_root = False

    RISK_LEVELS = {1, 2, 3}
    TEST_LEVELS = {1, 2, 3, 4, 5}

    def build_command(self, target: str, options: dict[str, Any]) -> list[str]:
        self.validate_options(options)
        cmd = [
            "sqlmap",
            "-u", target,
            "--batch",           # non-interactive
            "--no-cast",
            "--output-dir", "/tmp/sqlmap_x0",
        ]

        if options.get("level"):
            cmd.extend(["--level", str(options["level"])])
        else:
            cmd.extend(["--level", "2"])

        if options.get("risk"):
            cmd.extend(["--risk", str(options["risk"])])
        else:
            cmd.extend(["--risk", "1"])

        if options.get("dbs"):
            cmd.append("--dbs")

        if options.get("dump"):
            cmd.append("--dump")

        if options.get("dbms"):
            cmd.extend(["--dbms", options["dbms"]])

        if options.get("data"):
            cmd.extend(["--data", options["data"]])

        if options.get("cookie"):
            cmd.extend(["--cookie", options["cookie"]])

        if options.get("headers"):
            for header in options["headers"]:
                cmd.extend(["-H", header])

        if options.get("tamper"):
            cmd.extend(["--tamper", options["tamper"]])

        if options.get("proxy"):
            cmd.extend(["--proxy", options["proxy"]])

        cmd.append("--flush-session")
        return cmd

    def parse_output(self, lines: list[str]) -> dict[str, Any]:
        vulnerabilities: list[dict[str, str]] = []
        databases: list[str] = []
        dbms: str = "unknown"
        injectable_params: list[str] = []

        for line in lines:
            # Injectable parameter found
            param_match = re.search(r"Parameter '(.+?)' is vulnerable", line)
            if param_match:
                injectable_params.append(param_match.group(1))

            # Injection type
            type_match = re.search(r"Type:\s+(.+)", line)
            payload_match = re.search(r"Payload:\s+(.+)", line)
            if type_match:
                vuln: dict[str, str] = {"type": type_match.group(1).strip()}
                if payload_match:
                    vuln["payload"] = payload_match.group(1).strip()
                vulnerabilities.append(vuln)

            # DBMS detection
            dbms_match = re.search(r"back-end DBMS:\s+(.+)", line)
            if dbms_match:
                dbms = dbms_match.group(1).strip()

            # Database listing
            db_match = re.match(r"\[\*\]\s+(.+)", line)
            if db_match and "available databases" not in line:
                databases.append(db_match.group(1).strip())

        return {
            "vulnerable": len(injectable_params) > 0,
            "injectable_parameters": injectable_params,
            "injection_types": vulnerabilities,
            "dbms": dbms,
            "databases": databases,
        }

    def validate_options(self, options: dict[str, Any]) -> None:
        if "level" in options and options["level"] not in self.TEST_LEVELS:
            raise ValueError(f"Level must be 1–5, got {options['level']}")
        if "risk" in options and options["risk"] not in self.RISK_LEVELS:
            raise ValueError(f"Risk must be 1–3, got {options['risk']}")