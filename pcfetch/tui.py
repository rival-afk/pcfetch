import shlex
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.live import Live
from rich.layout import Layout
from rich import box

# lazy import inside functions to avoid circular dependency

console = Console()


def interactive_mode():
    console.print(Panel.fit(
        "[bold green]pcfetch TUI[/bold green]\n"
        "Type commands or 'help' for list, 'exit' to quit",
        border_style="green"
    ))
    while True:
        try:
            cmd = Prompt.ask("[bold cyan]pcfetch[/bold cyan]")
        except (EOFError, KeyboardInterrupt):
            break
        if not cmd:
            continue
        if cmd in ("exit", "quit", "q"):
            break
        if cmd == "help":
            _show_help()
            continue
        if cmd == "clear":
            console.clear()
            continue
        parts = shlex.split(cmd)
        try:
            from pcfetch.cli import execute
            execute(parts)
        except SystemExit:
            pass
        except Exception as e:
            console.print(f"[red]Error:[/red] {e}")


def _show_help():
    from pcfetch.utils.formatting import print_help
    print_help()
    console.print("\n[bold]TUI commands:[/bold]")
    console.print("  help           Show command reference")
    console.print("  clear          Clear screen")
    console.print("  exit/quit/q    Exit TUI")
    console.print("  <any pcfetch command>  Run it")


def watch_mode(urls: list[str], interval: int = 300):
    import time
    from datetime import datetime
    from pcfetch.cli import execute

    table = Table(title=f"Watching {len(urls)} URLs (refresh every {interval}s)", box=box.SIMPLE)
    table.add_column("URL", style="cyan")
    table.add_column("Price", style="green", justify="right")
    table.add_column("Updated", style="dim")
    with Live(table, refresh_per_second=1, screen=True) as live:
        while True:
            table.rows.clear()
            for url in urls:
                parts = ["watch", "--url", url]
                try:
                    results = execute(parts, return_output=True)
                    price = "?"
                    if results and len(results) > 0:
                        price = str(results[0].get("price", "?"))
                except Exception:
                    price = "err"
                table.add_row(url[:70], price, datetime.now().strftime("%H:%M:%S"))
            time.sleep(interval)
