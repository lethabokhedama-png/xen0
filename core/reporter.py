"""
Xen0 (X0) — Reporter
Generates structured JSON and HTML reports from completed scan jobs.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPORT_DIR = Path("data/reports")


class Reporter:
    """Turns raw scan job data into clean, exportable reports."""

    def __init__(self, report_dir: Path = REPORT_DIR) -> None:
        self.report_dir = report_dir
        self.report_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self, job_data: dict[str, Any], fmt: str = "json") -> Path:
        if fmt == "json":
            return self._write_json(job_data)
        elif fmt == "html":
            return self._write_html(job_data)
        else:
            raise ValueError(f"Unsupported report format: '{fmt}'. Use 'json' or 'html'.")

    def generate_all_formats(self, job_data: dict[str, Any]) -> dict[str, Path]:
        return {
            "json": self._write_json(job_data),
            "html": self._write_html(job_data),
        }

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _report_path(self, job_id: str, ext: str) -> Path:
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        return self.report_dir / f"x0_{job_id[:8]}_{ts}.{ext}"

    def _write_json(self, job_data: dict[str, Any]) -> Path:
        path = self._report_path(job_data.get("id", "unknown"), "json")
        report = {
            "meta": {
                "generator": "Xen0 (X0)",
                "version": "0.1.0",
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "author": "lethabokhedama-png",
                "repo": "https://github.com/lethabokhedama-png/xen0",
            },
            "scan": job_data,
        }
        path.write_text(json.dumps(report, indent=2, default=str))
        return path

    def _write_html(self, job_data: dict[str, Any]) -> Path:
        path = self._report_path(job_data.get("id", "unknown"), "html")
        html = self._render_html(job_data)
        path.write_text(html, encoding="utf-8")
        return path

    def _render_html(self, job: dict[str, Any]) -> str:
        tool = job.get("tool", "unknown").upper()
        target = job.get("target", "unknown")
        status = job.get("status", "unknown")
        created = job.get("created_at", "")
        finished = job.get("finished_at", "")
        results = job.get("parsed_results", {})
        output = job.get("output_lines", [])

        status_color = {
            "completed": "#00ff88",
            "failed": "#ff4444",
            "cancelled": "#ffaa00",
            "running": "#00aaff",
        }.get(status, "#888888")

        results_json = json.dumps(results, indent=2, default=str)
        raw_output = "\n".join(output[-200:])  # last 200 lines

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>X0 Report — {tool} @ {target}</title>
<style>
  :root {{
    --bg: #0a0a0f;
    --surface: #111118;
    --border: #1e1e2e;
    --accent: #00ff88;
    --text: #e2e8f0;
    --muted: #64748b;
    --font-mono: 'JetBrains Mono', 'Fira Code', monospace;
    --font-sans: 'Inter', system-ui, sans-serif;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ background: var(--bg); color: var(--text); font-family: var(--font-sans); padding: 2rem; }}
  header {{ border-bottom: 1px solid var(--border); padding-bottom: 1.5rem; margin-bottom: 2rem; }}
  .badge {{ display: inline-block; padding: 0.25rem 0.75rem; border-radius: 999px; font-size: 0.75rem;
            font-weight: 600; background: {status_color}22; color: {status_color}; border: 1px solid {status_color}44; }}
  h1 {{ font-size: 1.75rem; font-weight: 700; letter-spacing: -0.5px; margin-bottom: 0.5rem; }}
  h1 span {{ color: var(--accent); }}
  .meta {{ color: var(--muted); font-size: 0.875rem; margin-top: 0.5rem; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1.5rem; }}
  .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; }}
  .card h2 {{ font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; color: var(--muted);
              margin-bottom: 1rem; }}
  pre {{ background: #080810; border: 1px solid var(--border); border-radius: 6px; padding: 1rem;
         font-family: var(--font-mono); font-size: 0.8rem; overflow-x: auto; white-space: pre-wrap;
         word-break: break-all; max-height: 500px; overflow-y: auto; color: #a0aec0; }}
  .label {{ color: var(--muted); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px; }}
  .value {{ font-family: var(--font-mono); font-size: 0.9rem; color: var(--accent); margin-top: 0.25rem; }}
  footer {{ margin-top: 2rem; padding-top: 1rem; border-top: 1px solid var(--border);
            color: var(--muted); font-size: 0.75rem; text-align: center; }}
</style>
</head>
<body>
<header>
  <h1><span>X0</span> Scan Report</h1>
  <div style="margin-top: 0.5rem; display: flex; gap: 0.75rem; align-items: center;">
    <span class="badge">{status.upper()}</span>
    <span class="meta">Tool: <strong>{tool}</strong> &nbsp;·&nbsp; Target: <strong>{target}</strong></span>
  </div>
  <div class="meta" style="margin-top: 0.5rem;">
    Started: {created} &nbsp;·&nbsp; Finished: {finished}
  </div>
</header>

<div class="grid">
  <div class="card">
    <h2>Scan Info</h2>
    <div class="label">Job ID</div>
    <div class="value">{job.get('id', 'N/A')}</div>
    <div class="label" style="margin-top: 1rem;">Tool</div>
    <div class="value">{tool}</div>
    <div class="label" style="margin-top: 1rem;">Target</div>
    <div class="value">{target}</div>
    <div class="label" style="margin-top: 1rem;">Status</div>
    <div class="value" style="color: {status_color};">{status.upper()}</div>
  </div>
  <div class="card">
    <h2>Options</h2>
    <pre>{json.dumps(job.get('options', {}), indent=2)}</pre>
  </div>
</div>

<div class="card" style="margin-bottom: 1.5rem;">
  <h2>Parsed Results</h2>
  <pre>{results_json}</pre>
</div>

<div class="card">
  <h2>Raw Output (last 200 lines)</h2>
  <pre>{raw_output}</pre>
</div>

<footer>
  Generated by <strong>Xen0 (X0)</strong> v0.1.0 &nbsp;·&nbsp;
  <a href="https://github.com/lethabokhedama-png/xen0" style="color: var(--accent);">github.com/lethabokhedama-png/xen0</a>
</footer>
</body>
</html>
"""


reporter = Reporter()