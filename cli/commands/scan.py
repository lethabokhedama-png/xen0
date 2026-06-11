"""
Xen0 (X0) — CLI Scan Commands
x0 scan run | list | status | cancel
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

from core.engine import engine as x0_engine

app = typer.Typer(help="Run and manage penetration test scan jobs.", no_args_is_help=True)
console = Console()

STATUS_STYLE = {
    "pending":   "dim",
    "running":   "bold cyan",
    "completed": "bold green",
    "failed":    "bold red",
    "cancelled": "yellow",
}

DEFAULT_OUTPUT_DIR = Path("data")


# ── Output helpers ─────────────────────────────────────────────────────────────

def _resolve_output_path(output: str, fmt: str) -> Path:
    """
    Resolve the final save path from the --output value.

    Rules:
      bare name  e.g. 'my_scan'        → data/my_scan.json
      relative   e.g. 'results/my_scan' → results/my_scan.json
      absolute   e.g. '/tmp/my_scan'    → /tmp/my_scan.json

    Extension is appended automatically if not already present.
    Parent directories are created if they don't exist.
    """
    p = Path(output)

    # Append extension if missing
    if not p.suffix:
        p = p.with_suffix(f".{fmt}")

    # Bare filename with no directory → default to data/
    if p.parent == Path("."):
        p = DEFAULT_OUTPUT_DIR / p

    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _auto_output_path(job_data: dict, fmt: str) -> Path:
    """Generate a default path when user doesn't supply --output."""
    name = f"x0_{job_data['tool']}_{job_data['id'][:8]}"
    DEFAULT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return DEFAULT_OUTPUT_DIR / f"{name}.{fmt}"


def _save_json(job_data: dict, path: Path) -> Path:
    report = {
        "meta": {
            "generator": "Xen0 (X0)",
            "version": "0.1.0",
            "generated_at": datetime.now(timezone.utc).isoformat(),
        },
        "job_id": job_data["id"],
        "tool": job_data["tool"],
        "target": job_data["target"],
        "options": job_data.get("options", {}),
        "status": job_data["status"],
        "started_at": job_data.get("started_at"),
        "finished_at": job_data.get("finished_at"),
        "error": job_data.get("error"),
        "parsed_results": job_data.get("parsed_results", {}),
        "raw_output": job_data.get("output_lines", []),
    }
    path.write_text(json.dumps(report, indent=2, default=str))
    return path


def _save_txt(job_data: dict, path: Path) -> Path:
    results = job_data.get("parsed_results", {})
    lines = [
        "=" * 60,
        "  XENO (X0) SCAN REPORT",
        "=" * 60,
        f"  Job ID  : {job_data['id']}",
        f"  Tool    : {job_data['tool'].upper()}",
        f"  Target  : {job_data['target']}",
        f"  Status  : {job_data['status'].upper()}",
        f"  Started : {(job_data.get('started_at') or 'N/A')[:19]}",
        f"  Finished: {(job_data.get('finished_at') or 'N/A')[:19]}",
        "=" * 60,
        "",
        "[ PARSED RESULTS ]",
        "",
    ]

    def _flatten(obj, indent=0):
        prefix = "  " * indent
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, (dict, list)):
                    lines.append(f"{prefix}{k}:")
                    _flatten(v, indent + 1)
                else:
                    lines.append(f"{prefix}{k}: {v}")
        elif isinstance(obj, list):
            for item in obj:
                if isinstance(item, dict):
                    _flatten(item, indent)
                    lines.append("")
                else:
                    lines.append(f"{prefix}- {item}")
        else:
            lines.append(f"{prefix}{obj}")

    _flatten(results)

    if job_data.get("error"):
        lines += ["", "[ ERROR ]", job_data["error"]]

    lines += [
        "",
        "=" * 60,
        "  Raw Output (last 200 lines)",
        "=" * 60,
    ]
    lines.extend(job_data.get("output_lines", [])[-200:])

    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _save_output(job_data: dict, output: Optional[str], fmt: str) -> None:
    """Save scan results to file. Uses data/ by default, or the user-supplied path."""
    if output:
        path = _resolve_output_path(output, fmt)
    else:
        path = _auto_output_path(job_data, fmt)

    if fmt == "json":
        _save_json(job_data, path)
    else:
        _save_txt(job_data, path)

    console.print(f"\n[green]✓ Output saved →[/green] [cyan]{path}[/cyan]")


# ── run ────────────────────────────────────────────────────────────────────────

@app.command("run")
def run_scan(
    tool: str = typer.Option(..., "--tool", "-t", help="Tool: nmap|sqlmap|ffuf|nikto|nuclei|gobuster|metasploit"),
    target: str = typer.Option(..., "--target", "-T", help="Target IP, hostname, or URL"),
    profile: Optional[str] = typer.Option(None, "--profile", "-p", help="Scan profile (tool-specific)"),
    options_json: Optional[str] = typer.Option(None, "--options", "-o", help='Extra JSON options e.g. \'{"severity":"high"}\''),
    output: Optional[str] = typer.Option(None, "--output", "-O", help="Output path/filename e.g. my_scan or /tmp/results/my_scan (default: data/)"),
    fmt: str = typer.Option("json", "--format", "-f", help="Output format: json | txt"),
    save: bool = typer.Option(False, "--save", "-s", help="Auto-save output to data/ after scan completes"),
    no_stream: bool = typer.Option(False, "--no-stream", help="Submit and return immediately without streaming"),
) -> None:
    """Create and run a scan job, streaming output live to the terminal."""
    options: dict = {}

    if options_json:
        try:
            options = json.loads(options_json)
        except json.JSONDecodeError as e:
            console.print(f"[red]Invalid JSON options:[/red] {e}")
            raise typer.Exit(1)

    if profile:
        options["profile"] = profile

    if fmt not in ("json", "txt"):
        console.print("[red]--format must be 'json' or 'txt'[/red]")
        raise typer.Exit(1)

    try:
        job = x0_engine.create_job(tool=tool, target=target, options=options)
    except ValueError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)

    console.print(f"\n[bold green]✦ Xen0 Job Started[/bold green]")
    console.print(f"  [dim]ID    :[/dim] [cyan]{job.id}[/cyan]")
    console.print(f"  [dim]Tool  :[/dim] [yellow]{tool.upper()}[/yellow]")
    console.print(f"  [dim]Target:[/dim] {target}")
    if output:
        console.print(f"  [dim]Output:[/dim] {_resolve_output_path(output, fmt)}")
    elif save:
        console.print(f"  [dim]Output:[/dim] {_auto_output_path(job.to_dict(), fmt)}")
    console.print()

    if no_stream:
        asyncio.run(x0_engine.run_job(job.id))
        if output or save:
            _save_output(x0_engine.get_job(job.id).to_dict(), output, fmt)
        return

    # Live stream output
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold cyan]{task.description}"),
        TimeElapsedColumn(),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task(f"Running {tool.upper()} scan...", total=None)

        async def _stream():
            async for line in x0_engine.stream_job(job.id):
                progress.stop()
                _print_line(line)
                progress.start()

        asyncio.run(_stream())

    # Final summary
    final_job = x0_engine.get_job(job.id)
    status = final_job.status.value
    style = STATUS_STYLE.get(status, "white")

    console.print()
    console.print(Panel(
        f"[{style}]Status  :[/{style}] [{style}]{status.upper()}[/{style}]\n"
        f"[dim]Job ID  :[/dim] {job.id}\n"
        f"[dim]Findings:[/dim] {_count_findings(final_job.parsed_results)}",
        title="[bold]Scan Complete[/bold]",
        border_style="green" if status == "completed" else "red",
    ))

    if final_job.parsed_results:
        console.print("\n[bold]Parsed Results:[/bold]")
        console.print(Syntax(
            json.dumps(final_job.parsed_results, indent=2),
            "json",
            theme="monokai",
            line_numbers=False,
        ))

    # Save if requested
    if output or save:
        _save_output(final_job.to_dict(), output, fmt)
    else:
        console.print(
            f"\n[dim]Tip: add [bold]--save[/bold] to auto-save to data/, "
            f"or [bold]--output <path> --format json|txt[/bold] for a custom location.[/dim]"
        )


def _print_line(line: str) -> None:
    if line.startswith("[X0]"):
        console.print(f"[bold green]{line}[/bold green]")
    elif "[+]" in line:
        console.print(f"[green]{line}[/green]")
    elif "[-]" in line or "ERROR" in line.upper():
        console.print(f"[red]{line}[/red]")
    elif "WARNING" in line.upper():
        console.print(f"[yellow]{line}[/yellow]")
    else:
        console.print(f"[dim]{line}[/dim]")


def _count_findings(results: dict) -> int:
    return (
        results.get("total_findings")
        or results.get("total_open")
        or results.get("total_found")
        or 0
    )


# ── list ───────────────────────────────────────────────────────────────────────

@app.command("list")
def list_scans() -> None:
    """List all scan jobs in this session."""
    jobs = x0_engine.list_jobs()

    if not jobs:
        console.print("[dim]No scan jobs yet. Run [bold]x0 scan run[/bold] to start one.[/dim]")
        return

    table = Table(title="Xen0 — Scan Jobs", border_style="green", header_style="bold green")
    table.add_column("ID",       style="cyan",   no_wrap=True, width=12)
    table.add_column("Tool",     style="yellow", width=12)
    table.add_column("Target",   width=30)
    table.add_column("Status",   width=12)
    table.add_column("Findings", justify="right", width=10)
    table.add_column("Created",  width=20)

    for j in jobs:
        status = j["status"]
        style = STATUS_STYLE.get(status, "white")
        findings = str(_count_findings(j.get("parsed_results", {})))
        created = j["created_at"][:19].replace("T", " ")
        table.add_row(
            j["id"][:8] + "…",
            j["tool"].upper(),
            j["target"][:28],
            Text(status.upper(), style=style),
            findings,
            created,
        )

    console.print(table)


# ── status ─────────────────────────────────────────────────────────────────────

@app.command("status")
def scan_status(
    job_id: str = typer.Argument(..., help="Full job ID or unique prefix"),
    output: Optional[str] = typer.Option(None, "--output", "-O", help="Save results to path/filename"),
    fmt: str = typer.Option("json", "--format", "-f", help="Output format: json | txt"),
    save: bool = typer.Option(False, "--save", "-s", help="Auto-save to data/"),
) -> None:
    """Get full details and results for a scan job."""
    job = _resolve_job(job_id)
    data = job.to_dict()
    status = data["status"]
    style = STATUS_STYLE.get(status, "white")

    console.print(Panel(
        f"[{style}]{status.upper()}[/{style}]\n\n"
        f"[dim]ID      :[/dim] {data['id']}\n"
        f"[dim]Tool    :[/dim] {data['tool'].upper()}\n"
        f"[dim]Target  :[/dim] {data['target']}\n"
        f"[dim]Started :[/dim] {(data.get('started_at') or 'N/A')[:19].replace('T', ' ')}\n"
        f"[dim]Finished:[/dim] {(data.get('finished_at') or 'N/A')[:19].replace('T', ' ')}",
        title=f"[bold]Job: {data['id'][:8]}...[/bold]",
        border_style=style,
    ))

    if data["parsed_results"]:
        console.print("\n[bold]Parsed Results:[/bold]")
        console.print(Syntax(json.dumps(data["parsed_results"], indent=2), "json", theme="monokai"))

    if data["error"]:
        console.print(f"\n[red]Error:[/red] {data['error']}")

    if output or save:
        _save_output(data, output, fmt)


# ── cancel ─────────────────────────────────────────────────────────────────────

@app.command("cancel")
def cancel_scan(job_id: str = typer.Argument(..., help="Job ID or prefix to cancel")) -> None:
    """Cancel a running scan job."""
    job = _resolve_job(job_id)
    asyncio.run(job.cancel())
    console.print(f"[yellow]✗ Job {job.id[:8]}... cancelled.[/yellow]")


# ── helpers ────────────────────────────────────────────────────────────────────

def _resolve_job(job_id: str):
    """Resolve a full or prefix job ID."""
    try:
        return x0_engine.get_job(job_id)
    except KeyError:
        all_jobs = x0_engine.list_jobs()
        matches = [j for j in all_jobs if j["id"].startswith(job_id)]
        if len(matches) == 1:
            return x0_engine.get_job(matches[0]["id"])
        elif len(matches) > 1:
            console.print(f"[yellow]Ambiguous prefix '{job_id}' — {len(matches)} matches. Use more characters.[/yellow]")
            raise typer.Exit(1)
        else:
            console.print(f"[red]Job '{job_id}' not found.[/red]")
            raise typer.Exit(1)