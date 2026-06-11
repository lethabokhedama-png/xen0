"""
Xen0 (X0) — CLI Tools Commands
x0 tools list | info
"""

from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from core.engine import engine as x0_engine

app = typer.Typer(help="List and inspect available tools.", no_args_is_help=True)
console = Console()

CATEGORY_STYLE = {
    "network": "cyan",
    "web":     "green",
    "recon":   "yellow",
    "exploit": "red",
    "api":     "magenta",
}


@app.command("list")
def list_tools() -> None:
    """List all available tools with category and description."""
    tools = x0_engine.list_tools()

    table = Table(
        title="Xen0 (X0) — Available Tools",
        border_style="green",
        header_style="bold green",
        show_lines=True,
    )
    table.add_column("Name",         style="bold yellow", width=14)
    table.add_column("Display",      width=14)
    table.add_column("Category",     width=10)
    table.add_column("Root?",        justify="center", width=7)
    table.add_column("Description",  width=55)

    for t in tools:
        cat = t["category"]
        cat_style = CATEGORY_STYLE.get(cat, "white")
        root = "[red]Yes[/red]" if t["requires_root"] else "[green]No[/green]"
        table.add_row(
            t["name"],
            t["display_name"],
            f"[{cat_style}]{cat}[/{cat_style}]",
            root,
            t["description"],
        )

    console.print()
    console.print(table)
    console.print(f"\n  [dim]{len(tools)} tools registered. Run [bold]x0 tools info <name>[/bold] for details.[/dim]\n")


@app.command("info")
def tool_info(name: str = typer.Argument(..., help="Tool name e.g. nmap, sqlmap, nuclei")) -> None:
    """Show detailed info for a specific tool."""
    try:
        tool = x0_engine.get_tool(name)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    info = tool.info()
    cat = info["category"]
    cat_style = CATEGORY_STYLE.get(cat, "white")

    console.print(Panel(
        f"[bold yellow]{info['display_name']}[/bold yellow]  ([dim]{info['name']}[/dim])\n\n"
        f"[dim]Category   :[/dim] [{cat_style}]{cat}[/{cat_style}]\n"
        f"[dim]Requires root:[/dim] {'[red]Yes[/red]' if info['requires_root'] else '[green]No[/green]'}\n\n"
        f"{info['description']}",
        title=f"[bold]Tool Info — {name}[/bold]",
        border_style="yellow",
    ))

    # Show profile/option hints per tool
    _print_hints(name)


def _print_hints(name: str) -> None:
    hints = {
        "nmap": (
            "Profiles: quick | full | service | stealth | udp | vuln | os\n"
            "Example:  x0 scan run --tool nmap --target 10.0.0.1 --profile vuln"
        ),
        "sqlmap": (
            "Options: level (1-5), risk (1-3), dbs, dump, dbms, cookie\n"
            "Example:  x0 scan run --tool sqlmap --target 'http://site.com/page?id=1'"
        ),
        "ffuf": (
            "Modes: dir | vhost | param\n"
            "Example:  x0 scan run --tool ffuf --target https://site.com --options '{\"mode\":\"dir\"}'"
        ),
        "nikto": (
            "Options: port, ssl, tuning, proxy, auth\n"
            "Example:  x0 scan run --tool nikto --target https://site.com"
        ),
        "nuclei": (
            "Options: severity (info/low/medium/high/critical), tags, templates\n"
            "Example:  x0 scan run --tool nuclei --target https://site.com --options '{\"severity\":\"high,critical\"}'"
        ),
        "gobuster": (
            "Modes: dir | dns | vhost | fuzz\n"
            "Example:  x0 scan run --tool gobuster --target https://site.com --options '{\"mode\":\"dir\"}'"
        ),
        "metasploit": (
            "Modes: module | auxiliary | payload | search\n"
            "Example:  x0 scan run --tool metasploit --target 10.0.0.1 --options '{\"mode\":\"search\",\"search_term\":\"smb\"}'"
        ),
    }

    if name in hints:
        console.print(Panel(hints[name], title="[dim]Usage Hints[/dim]", border_style="dim"))