"""
Xen0 (X0) — Ffuf Tool Wrapper
Fast web fuzzer for directory, file, and parameter discovery.
"""

from __future__ import annotations

import json
import re
from typing import Any

from core.tools import BaseTool

DEFAULT_WORDLIST = "/usr/share/seclists/Discovery/Web-Content/common.txt"


class FfufTool(BaseTool):
    name = "ffuf"
    display_name = "Ffuf"
    description = "Fast web fuzzer for directory enumeration, file discovery, and parameter brute-forcing."
    category = "web"
    requires_root = False

    MODES = {"dir", "vhost", "param"}

    def build_command(self, target: str, options: dict[str, Any]) -> list[str]:
        self.validate_options(options)

        mode = options.get("mode", "dir")
        wordlist = options.get("wordlist", DEFAULT_WORDLIST)

        if mode == "dir":
            url = target.rstrip("/") + "/FUZZ"
        elif mode == "vhost":
            url = target
        elif mode == "param":
            param = options.get("param", "id")
            url = f"{target}?{param}=FUZZ"
        else:
            url = target

        cmd = [
            "ffuf",
            "-u", url,
            "-w", wordlist,
            "-o", "/tmp/ffuf_x0.json",
            "-of", "json",
            "-t", str(options.get("threads", 40)),
            "-timeout", str(options.get("timeout", 10)),
        ]

        if mode == "vhost":
            cmd.extend(["-H", f"Host: FUZZ.{target}"])

        if options.get("extensions"):
            cmd.extend(["-e", options["extensions"]])

        if options.get("filter_codes"):
            cmd.extend(["-fc", options["filter_codes"]])
        else:
            cmd.extend(["-fc", "404"])

        if options.get("filter_size"):
            cmd.extend(["-fs", str(options["filter_size"])])

        if options.get("headers"):
            for h in options["headers"]:
                cmd.extend(["-H", h])

        if options.get("follow_redirects"):
            cmd.append("-r")

        if options.get("recursion"):
            cmd.extend(["-recursion", "-recursion-depth", str(options.get("recursion_depth", 2))])

        return cmd

    def parse_output(self, lines: list[str]) -> dict[str, Any]:
        results: list[dict[str, Any]] = []
        summary: dict[str, Any] = {}

        # Try to parse the JSON output file reference from lines
        json_lines = [l for l in lines if l.strip().startswith("{")]
        for jl in json_lines:
            try:
                data = json.loads(jl)
                if "results" in data:
                    for r in data["results"]:
                        results.append({
                            "url": r.get("url", ""),
                            "status": r.get("status", 0),
                            "length": r.get("length", 0),
                            "words": r.get("words", 0),
                            "lines": r.get("lines", 0),
                            "redirect": r.get("redirectlocation", ""),
                        })
                    summary = data.get("config", {})
                    break
            except json.JSONDecodeError:
                pass

        # Fallback: parse text output
        if not results:
            for line in lines:
                match = re.search(
                    r"\[Status:\s*(\d+),\s*Size:\s*(\d+).*?\]\s+\*\s+FUZZ:\s+(.+)", line
                )
                if match:
                    results.append({
                        "status": int(match.group(1)),
                        "length": int(match.group(2)),
                        "path": match.group(3).strip(),
                    })

        status_groups: dict[int, int] = {}
        for r in results:
            code = r.get("status", 0)
            status_groups[code] = status_groups.get(code, 0) + 1

        return {
            "total_found": len(results),
            "results": results,
            "status_breakdown": status_groups,
            "config_summary": summary,
        }

    def validate_options(self, options: dict[str, Any]) -> None:
        if "mode" in options and options["mode"] not in self.MODES:
            raise ValueError(f"Mode must be one of {self.MODES}, got '{options['mode']}'")