"""
Xen0 (X0) — CLI Entry Point
Usage: x0 [command] [options]
"""

from __future__ import annotations

import typer
from rich.console import Console
from rich.text import Text

from cli.commands import scan, report, tools

app = typer.Typer(
    name="x0",
    help="Xen0 (X0) — Unified penetration testing framework.",
    rich_markup_mode="rich",
    no_args_is_help=True,
)

console = Console()

app.add_typer(scan.app,   name="scan",   help="[bold green]Run and manage scan jobs[/bold green]")
app.add_typer(report.app, name="report", help="[bold blue]Generate and view reports[/bold blue]")
app.add_typer(tools.app,  name="tools",  help="[bold yellow]List available tools[/bold yellow]")


def _banner() -> None:
    console.print()
    console.print(Text("  ██╗  ██╗███████╗███╗   ██╗ ██████╗ ", style="bold green"))
    console.print(Text("  ╚██╗██╔╝██╔════╝████╗  ██║██╔═████╗", style="bold green"))
    console.print(Text("   ╚███╔╝ █████╗  ██╔██╗ ██║██║██╔██║", style="bold green"))
    console.print(Text("   ██╔██╗ ██╔══╝  ██║╚██╗██║████╔╝██║", style="bold green"))
    console.print(Text("  ██╔╝ ██╗███████╗██║ ╚████║╚██████╔╝", style="bold green"))
    console.print(Text("  ╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝ ╚═════╝ ", style="bold green"))
    console.print()
    console.print("  [dim]Unified Penetration Testing Framework[/dim]")
    console.print("  [dim]github.com/lethabokhedama-png/xen0[/dim]")
    console.print()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    """Xen0 (X0) — run [bold green]x0 --help[/bold green] to see all commands."""
    if ctx.invoked_subcommand is None:
        _banner()
        console.print(ctx.get_help())


if __name__ == "__main__":
    app()