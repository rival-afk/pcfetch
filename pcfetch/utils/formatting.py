from typing import Any

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich import box

console = Console()


def print_results(results: list[dict[str, Any]], title: str = "Results"):
    if not results:
        console.print(Panel("[yellow]No results found[/yellow]", title=title))
        return
    table = Table(title=title, box=box.ROUNDED, header_style="bold cyan")
    keys = list(results[0].keys()) if results else []
    for k in keys:
        style = "green" if k in ("name", "model") else "white"
        table.add_column(k, style=style)
    for r in results:
        row = []
        for k in keys:
            v = r.get(k, "")
            if isinstance(v, float):
                row.append(f"{v:,.2f}" if v else "-")
            elif isinstance(v, dict):
                parts = [f"{kk}={vv}" for kk, vv in v.items()]
                row.append(", ".join(parts) or "-")
            elif isinstance(v, list):
                row.append(f"[{len(v)} items]")
            else:
                row.append(str(v) if v else "-")
        table.add_row(*row)
    console.print(table)


def print_component(comp: dict[str, Any], title: str = ""):
    t = title or comp.get("name", comp.get("model", "Component"))
    if "error" in comp:
        console.print(Panel(f"[red]{comp['error']}[/red]", title=t))
        return
    lines = []
    for k, v in comp.items():
        if k in ("specs", "benchmarks", "source"):
            continue
        lines.append(f"[bold]{k}:[/bold] {v}")
    specs = comp.get("specs", {})
    if specs:
        lines.append("")
        lines.append("[bold underline]Specifications:[/bold underline]")
        for k, v in specs.items():
            lines.append(f"  {k}: {v}")
    benches = comp.get("benchmarks", [])
    if benches:
        lines.append("")
        lines.append("[bold underline]Benchmarks:[/bold underline]")
        for b in benches:
            lines.append(f"  {b.get('name', '?')}: {b.get('score', '?')}")
    console.print(Panel("\n".join(lines), title=t))


def print_price_table(results: list[dict[str, Any]], title: str = "Prices"):
    if not results:
        console.print("[yellow]No price data[/yellow]")
        return
    table = Table(title=title, box=box.SIMPLE, header_style="bold magenta")
    table.add_column("Name", style="cyan")
    table.add_column("Price", style="green", justify="right")
    table.add_column("Currency")
    table.add_column("In Stock")
    table.add_column("Source")
    for r in results:
        price = r.get("price")
        price_str = f"{price:,.2f}" if price else "-"
        table.add_row(
            r.get("name", "?")[:60],
            price_str,
            r.get("currency", ""),
            "YES" if r.get("in_stock", True) else "NO",
            r.get("source", ""),
        )
    console.print(table)


def print_help():
    panels = []
    categories = [
        ("SEARCH & FIND",
         "pcfetch search <category> <query>\n"
         "pcfetch find <category> --min-price=N --max-price=N\n"
         "pcfetch find <category> --min-cores=N --socket=AM5"),
        ("COMPARE",
         "pcfetch compare cpu <model1> <model2> [...]\n"
         "pcfetch compare gpu <model1> <model2> [...]\n"
         "pcfetch compare price <category> <model1> <model2>"),
        ("BENCHMARKS",
         "pcfetch bench cpu <model>\n"
         "pcfetch bench gpu <model>\n"
         "pcfetch bench compare <model1> <model2>"),
        ("SOURCES",
         "pcfetch aliexpress <query> [--max-price=N]\n"
         "pcfetch onliner <category> [--query=...]\n"
         "pcfetch technical cpu <model>\n"
         "pcfetch technical gpu <model>"),
        ("BUILDS",
         "pcfetch build --cpu=... --gpu=... --budget=N\n"
         "pcfetch compatibility --cpu=... --motherboard=...\n"
         "pcfetch bundle --budget=N --purpose=gaming"),
        ("MONITORING",
         "pcfetch watch --url=... --condition=\"price<...\"\n"
         "pcfetch price-history <model>"),
    ]
    for title, content in categories:
        panels.append(Panel(content, title=f"[bold cyan]{title}[/bold cyan]", width=50))
    console.print("\n")
    console.print(Panel.fit("[bold yellow]pcfetch[/bold yellow] - PC Part Fetcher", border_style="green"))
    console.print(Columns(panels))
    console.print("\n[dim]Use 'pcfetch <command> --help' for details on a specific command[/dim]")
