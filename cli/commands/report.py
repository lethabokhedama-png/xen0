"""
Xen0 (X0) — CLI Report Commands
x0 report generate | list
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from core.engine import engine as x0_engine
from core.reporter import reporter

app = typer.Typer(help="Generate and manage scan reports.", no_args_is_help=True)
console = Console()


@app.command("generate")
def generate_report(
    job_id: str = typer.Argument(..., help="Job ID to generate report for"),
    fmt: str = typer.Option("json", "--format", "-f", help="Format: json | html | all"),
    open_report: bool = typer.Option(False, "--open", "-o", help="Open the report after generation"),
) -> None:
    """Generate a report for a completed scan job."""
    try:
        job = x0_engine.get_job(job_id)
    except KeyError:
        # Try prefix match
        all_jobs = x0_engine.list_jobs()
        matches = [j for j in all_jobs if j["id"].startswith(job_id)]
        if len(matches) == 1:
            job = x0_engine.get_job(matches[0]["id"])
        else:
            console.print(f"[red]Job '{job_id}' not found.[/red]")
            raise typer.Exit(1)

    data = job.to_dict()

    if fmt == "all":
        paths = reporter.generate_all_formats(data)
        for f, p in paths.items():
            console.print(f"[green]✓[/green] [{f.upper()}] {p}")
            if open_report:
                _open_file(p)
    else:
        path = reporter.generate(data, fmt=fmt)
        console.print(f"[green]✓ Report saved:[/green] {path}")
        if open_report:
            _open_file(path)


@app.command("list")
def list_reports() -> None:
    """List all generated reports."""
    report_dir = Path("data/reports")
    if not report_dir.exists():
        console.print("[dim]No reports directory found.[/dim]")
        return

    files = sorted(report_dir.glob("x0_*"), key=lambda f: f.stat().st_mtime, reverse=True)

    if not files:
        console.print("[dim]No reports found. Run [bold]x0 report generate <job-id>[/bold] first.[/dim]")
        return

    table = Table(title="Xen0 — Reports", border_style="blue", header_style="bold blue")
    table.add_column("Filename",  width=40)
    table.add_column("Format",   width=8)
    table.add_column("Size",     justify="right", width=10)
    table.add_column("Modified", width=20)

    import datetime
    for f in files:
        stat = f.stat()
        size = f"{stat.st_size / 1024:.1f} KB"
        mtime = datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
        ext = f.suffix.lstrip(".")
        fmt_style = "green" if ext == "json" else "cyan"
        table.add_row(f.name, f"[{fmt_style}]{ext.upper()}[/{fmt_style}]", size, mtime)

    console.print(table)


def _open_file(path: Path) -> None:
    """Open file in default system viewer."""
    try:
        if sys.platform == "darwin":
            subprocess.run(["open", str(path)], check=False)
        elif sys.platform.startswith("linux"):
            subprocess.run(["xdg-open", str(path)], check=False)
        elif sys.platform == "win32":
            subprocess.run(["start", str(path)], shell=True, check=False)
    except Exception:
        pass