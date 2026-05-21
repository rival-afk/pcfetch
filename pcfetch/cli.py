import argparse
import sys
from typing import Any

from pcfetch.scrapers.aliexpress import AliexpressScraper
from pcfetch.scrapers.onliner import OnlinerScraper
from pcfetch.scrapers.technical_city import TechnicalCityScraper
from pcfetch.scrapers.dns_shop import DNSScraper
from pcfetch.scrapers.pc_builds import PCBuildsScraper
from pcfetch.utils.formatting import (
    console,
    print_results,
    print_component,
    print_price_table,
    print_help,
)
from pcfetch.tui import interactive_mode, watch_mode


def execute(args: list[str], return_output: bool = False) -> Any:
    """Execute parsed args, used by both CLI and TUI."""
    parser = _build_parser()
    parsed = parser.parse_args(args)

    if not hasattr(parsed, "func"):
        parser.print_help()
        return

    return parsed.func(parsed, return_output=return_output)


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pcfetch",
        description="PC Part Fetcher — сбор данных о комплектующих",
    )
    p.add_argument("--tui", action="store_true", help="Interactive TUI mode")
    p.add_argument("--watch", nargs="+", metavar="URL", help="Watch URLs for price changes")

    sub = p.add_subparsers(metavar="", dest="command")

    # --- search ---
    sp = sub.add_parser("search", help="Search components on all sources")
    sp.add_argument("category", nargs="?", default="", help="cpu/gpu/ram/storage/motherboard/psu")
    sp.add_argument("query", help="Search query")
    sp.add_argument("--source", default="all", choices=["all", "aliexpress", "onliner", "dns-shop"])
    sp.add_argument("--max-price", type=float)
    sp.add_argument("--min-price", type=float)
    sp.set_defaults(func=cmd_search)

    # --- dns ---
    sp = sub.add_parser("dns", help="Search on DNS-shop.ru")
    sp.add_argument("category", nargs="?", default="", help="cpu/gpu/ram/...")
    sp.add_argument("--query", default="", help="Search query")
    sp.add_argument("--page", type=int, default=1)
    sp.add_argument("--url", help="Product URL for details")
    sp.set_defaults(func=cmd_dns)

    # --- pcb ---
    sp = sub.add_parser("pcb", help="Data from pc-builds.com (benchmarks)")
    sp.add_argument("type", choices=["cpu", "gpu"])
    sp.add_argument("model")
    sp.set_defaults(func=cmd_pcb)

    # --- bottleneck ---
    sp = sub.add_parser("bottleneck", help="CPU-GPU bottleneck calculator")
    sp.add_argument("cpu", help="CPU model")
    sp.add_argument("gpu", help="GPU model")
    sp.set_defaults(func=cmd_bottleneck)

    # --- find ---
    sp = sub.add_parser("find", help="Find components with filters")
    sp.add_argument("category", help="cpu/gpu/ram")
    sp.add_argument("--max-price", type=float)
    sp.add_argument("--min-price", type=float)
    sp.add_argument("--min-cores", type=int)
    sp.add_argument("--socket")
    sp.add_argument("--min-vram", type=int)
    sp.add_argument("--source", default="all")
    sp.set_defaults(func=cmd_find)

    # --- compare ---
    sp = sub.add_parser("compare", help="Compare components")
    sp.add_argument("type", help="cpu/gpu/price")
    sp.add_argument("models", nargs="+", help="Model names")
    sp.set_defaults(func=cmd_compare)

    # --- bench ---
    sp = sub.add_parser("bench", help="Benchmark data")
    sp.add_argument("type", help="cpu/gpu")
    sp.add_argument("model")
    sp.add_argument("compare", nargs="*", help="Compare with other models")
    sp.set_defaults(func=cmd_bench)

    # --- aliexpress ---
    sp = sub.add_parser("aliexpress", help="Search on Aliexpress")
    sp.add_argument("query")
    sp.add_argument("--max-price", type=float)
    sp.add_argument("--min-price", type=float)
    sp.add_argument("--detail", action="store_true", help="Get product details")
    sp.add_argument("--url", help="Product URL for details")
    sp.set_defaults(func=cmd_aliexpress)

    # --- onliner ---
    sp = sub.add_parser("onliner", help="Search on Onliner.by")
    sp.add_argument("category", nargs="?", default="", help="cpu/gpu/ram/...")
    sp.add_argument("--query", default="")
    sp.add_argument("--page", type=int, default=1)
    sp.set_defaults(func=cmd_onliner)

    # --- technical ---
    sp = sub.add_parser("technical", help="Data from technical.city")
    sp.add_argument("type", choices=["cpu", "gpu"])
    sp.add_argument("model")
    sp.set_defaults(func=cmd_technical)

    # --- build ---
    sp = sub.add_parser("build", help="Generate PC build")
    sp.add_argument("--cpu")
    sp.add_argument("--gpu")
    sp.add_argument("--ram")
    sp.add_argument("--motherboard")
    sp.add_argument("--storage")
    sp.add_argument("--psu")
    sp.add_argument("--budget", type=float)
    sp.add_argument("--purpose", default="gaming", choices=["gaming", "workstation", "office", "budget"])
    sp.set_defaults(func=cmd_build)

    # --- compatibility ---
    sp = sub.add_parser("compatibility", help="Check component compatibility")
    sp.add_argument("--cpu")
    sp.add_argument("--motherboard")
    sp.add_argument("--ram")
    sp.add_argument("--gpu")
    sp.add_argument("--psu-wattage", type=int)
    sp.set_defaults(func=cmd_compatibility)

    # --- bundle ---
    sp = sub.add_parser("bundle", help="Find best bundle deals")
    sp.add_argument("--budget", type=float, required=True)
    sp.add_argument("--purpose", default="gaming", choices=["gaming", "workstation", "office"])
    sp.set_defaults(func=cmd_bundle)

    # --- watch ---
    sp = sub.add_parser("watch", help="Monitor price changes")
    sp.add_argument("--url", required=True)
    sp.add_argument("--condition", default="")
    sp.set_defaults(func=cmd_watch)

    # --- price-history ---
    sp = sub.add_parser("price-history", help="Price history for component")
    sp.add_argument("model")
    sp.set_defaults(func=cmd_price_history)

    # --- cache ---
    sp = sub.add_parser("cache", help="Manage cache")
    sp.add_argument("action", choices=["clear", "size"])
    sp.set_defaults(func=cmd_cache)

    return p


def cmd_search(parsed, return_output=False):
    results = []
    if parsed.source in ("all", "aliexpress"):
        with AliexpressScraper() as s:
            results.extend(s.search(parsed.query, max_price=parsed.max_price, min_price=parsed.min_price))
    if parsed.source in ("all", "onliner"):
        with OnlinerScraper() as s:
            results.extend(s.search(parsed.query, category=parsed.category))
    if parsed.source in ("all", "dns-shop"):
        with DNSScraper() as s:
            results.extend(s.search(parsed.query, category=parsed.category))
    if return_output:
        return results
    print_price_table(results, title=f"Search: {parsed.query}")


def cmd_dns(parsed, return_output=False):
    with DNSScraper() as s:
        if parsed.url:
            result = s.get_product_details(parsed.url)
            if return_output:
                return [result]
            print_component(result)
            return
        if parsed.query:
            results = s.search(parsed.query, category=parsed.category)
        else:
            results = s.search_category(parsed.category, page=parsed.page)
    if return_output:
        return results
    cat = parsed.category or "all"
    print_price_table(results, title=f"DNS-shop: {cat}")


def cmd_pcb(parsed, return_output=False):
    with PCBuildsScraper() as s:
        if parsed.type == "cpu":
            result = s.cpu_info(parsed.model)
        else:
            result = s.gpu_info(parsed.model)
    if return_output:
        return [result]
    print_component(result)


def cmd_bottleneck(parsed, return_output=False):
    with PCBuildsScraper() as s:
        result = s.cpu_bottleneck(parsed.cpu, parsed.gpu)
    if return_output:
        return [result]
    print_component(result, title=f"Bottleneck: {parsed.cpu} + {parsed.gpu}")


def cmd_find(parsed, return_output=False):
    results = []
    with OnlinerScraper() as s:
        results = s.search_category(parsed.category)
    filters = []
    if parsed.max_price is not None:
        results = [r for r in results if r.get("price") is not None and r["price"] <= parsed.max_price]
        filters.append(f"max_price={parsed.max_price}")
    if parsed.min_price is not None:
        results = [r for r in results if r.get("price") is not None and r["price"] >= parsed.min_price]
        filters.append(f"min_price={parsed.min_price}")
    if return_output:
        return results
    title = f"Find {parsed.category}"
    if filters:
        title += f" ({', '.join(filters)})"
    print_price_table(results, title=title)


def cmd_compare(parsed, return_output=False):
    results = []
    if parsed.type == "cpu":
        with TechnicalCityScraper() as s:
            results = s.compare_cpu(parsed.models)
        with PCBuildsScraper() as s:
            results.extend(s.compare_cpu(parsed.models))
    elif parsed.type == "gpu":
        with TechnicalCityScraper() as s:
            results = s.compare_gpu(parsed.models)
        with PCBuildsScraper() as s:
            results.extend(s.compare_gpu(parsed.models))
    elif parsed.type == "price":
        for model in parsed.models:
            with AliexpressScraper() as s:
                results.extend(s.search(model))
            with OnlinerScraper() as s:
                results.extend(s.search(model))
    if return_output:
        return results
    for r in results:
        print_component(r)


def cmd_bench(parsed, return_output=False):
    results = []
    with TechnicalCityScraper() as s:
        if parsed.type == "cpu":
            results.append(s.cpu_info(parsed.model))
            for other in parsed.compare:
                results.append(s.cpu_info(other))
        else:
            results.append(s.gpu_info(parsed.model))
            for other in parsed.compare:
                results.append(s.gpu_info(other))
    with PCBuildsScraper() as s:
        if parsed.type == "cpu":
            results.append(s.cpu_info(parsed.model))
        else:
            results.append(s.gpu_info(parsed.model))
    if return_output:
        return results
    for r in results:
        print_component(r)


def cmd_aliexpress(parsed, return_output=False):
    with AliexpressScraper() as s:
        if parsed.url:
            result = s.get_product_details(parsed.url)
            if return_output:
                return [result]
            print_component(result)
            return
        if parsed.detail:
            results = s.search(parsed.query, max_price=parsed.max_price, min_price=parsed.min_price)
            detailed = []
            for r in results[:5]:
                if r.get("url"):
                    detailed.append(s.get_product_details(r["url"]))
                else:
                    detailed.append(r)
            if return_output:
                return detailed
            for d in detailed:
                print_component(d)
            return
        results = s.search(parsed.query, max_price=parsed.max_price, min_price=parsed.min_price)
    if return_output:
        return results
    print_price_table(results, title=f"Aliexpress: {parsed.query}")


def cmd_onliner(parsed, return_output=False):
    with OnlinerScraper() as s:
        if parsed.query:
            results = s.search(parsed.query, category=parsed.category)
        else:
            results = s.search_category(parsed.category, page=parsed.page)
    if return_output:
        return results
    cat = parsed.category or "all"
    print_price_table(results, title=f"Onliner: {cat}")


def cmd_technical(parsed, return_output=False):
    with TechnicalCityScraper() as s:
        if parsed.type == "cpu":
            result = s.cpu_info(parsed.model)
        else:
            result = s.gpu_info(parsed.model)
    if return_output:
        return [result]
    print_component(result)


def cmd_build(parsed, return_output=False):
    from pcfetch.models.components import CATEGORY_MAP
    components = {}
    budget = parsed.budget or 0
    spent = 0.0
    for attr in ("cpu", "gpu", "ram", "motherboard", "storage", "psu"):
        val = getattr(parsed, attr, None)
        if val:
            with OnlinerScraper() as s:
                results = s.search(val, category=attr)
            if results:
                comp = results[0]
                components[attr] = comp
                if comp.get("price"):
                    spent += comp["price"]
    if return_output:
        return {"components": components, "total": spent, "budget": budget}
    from pcfetch.utils.formatting import print_results
    print_results(list(components.values()), title=f"Build: {parsed.purpose}")
    remaining = budget - spent if budget else 0
    console.print(f"[bold]Total:[/bold] {spent:,.2f} BYN" + (f" [bold]Remaining:[/bold] {remaining:,.2f} BYN" if budget else ""))


def cmd_compatibility(parsed, return_output=False):
    issues = []
    # CPU-Motherboard socket
    socket_map = {
        "ryzen": "AM5", "intel": "LGA1700",
        "7500f": "AM5", "7600": "AM5", "7800x3d": "AM5", "7950x": "AM5",
        "12400f": "LGA1700", "12600k": "LGA1700", "13600k": "LGA1700", "14600k": "LGA1700",
    }
    if parsed.cpu and parsed.motherboard:
        cpu_socket = "?"
        for key, sock in socket_map.items():
            if key in parsed.cpu.lower():
                cpu_socket = sock
                break
        mobo_socket = "?"
        for key, sock in socket_map.items():
            if key in parsed.motherboard.lower():
                mobo_socket = sock
                break
        if cpu_socket != "?" and mobo_socket != "?" and cpu_socket != mobo_socket:
            issues.append(f"Socket mismatch: CPU={cpu_socket}, Motherboard={mobo_socket}")
    if parsed.psu_wattage and parsed.gpu:
        gpu_watt_map = {"4060": 115, "4070": 200, "4080": 320, "4090": 450, "": 150}
        gpu_watt = 150
        for key, watt in gpu_watt_map.items():
            if key and key in parsed.gpu.lower():
                gpu_watt = watt
                break
        if parsed.psu_wattage < gpu_watt + 100:
            issues.append(f"PSU too weak: {parsed.psu_wattage}W (need >{gpu_watt + 100}W)")
    if return_output:
        return {"compatible": len(issues) == 0, "issues": issues}
    if issues:
        console.print("[red]Compatibility issues:[/red]")
        for issue in issues:
            console.print(f"  - {issue}")
    else:
        console.print("[green]All components are compatible![/green]")


def cmd_bundle(parsed, return_output=False):
    bundles = {
        "gaming": {"cpu": "Ryzen 5 7500F", "gpu": "RTX 4060", "ram": "DDR5-6000 16GB",
                    "motherboard": "B650", "storage": "1TB NVMe", "psu": "650W"},
        "workstation": {"cpu": "Ryzen 9 7950X", "gpu": "RTX 4080", "ram": "DDR5-6000 64GB",
                        "motherboard": "X670E", "storage": "2TB NVMe", "psu": "850W"},
        "office": {"cpu": "Ryzen 5 7600", "gpu": "Integrated", "ram": "DDR5-5200 16GB",
                   "motherboard": "B650", "storage": "500GB NVMe", "psu": "500W"},
    }
    bundle = bundles.get(parsed.purpose, bundles["gaming"])
    results = []
    with OnlinerScraper() as s:
        for cat, model in bundle.items():
            res = s.search(model, category=cat)
            if res:
                results.append(res[0])
            else:
                results.append({"name": f"{cat}: {model}", "price": None, "source": "recommended"})
    if return_output:
        return {"purpose": parsed.purpose, "budget": parsed.budget, "components": results}
    from pcfetch.utils.formatting import print_price_table
    print_price_table(results, title=f"Bundle: {parsed.purpose} (budget: {parsed.budget})")


def cmd_watch(parsed, return_output=False):
    if parsed.url:
        from pcfetch.tui import watch_mode
        watch_mode([parsed.url])
    return []


def cmd_price_history(parsed, return_output=False):
    console.print(f"[yellow]Price history for '{parsed.model}' not implemented yet[/yellow]")
    return []


def cmd_cache(parsed, return_output=False):
    from pcfetch import cache
    if parsed.action == "clear":
        cache.clear()
        console.print("[green]Cache cleared[/green]")
    elif parsed.action == "size":
        import os
        from pcfetch.cache import CACHE_DIR
        size = 0
        count = 0
        if CACHE_DIR.exists():
            for f in CACHE_DIR.iterdir():
                if f.is_file():
                    size += f.stat().st_size
                    count += 1
        console.print(f"Cache: {count} files, {size / 1024:.1f} KB")


def main():
    args = sys.argv[1:]
    if not args:
        print_help()
        return
    if "--tui" in args:
        interactive_mode()
        return
    if "--watch" in args:
        idx = args.index("--watch")
        urls = args[idx + 1:]
        if urls:
            watch_mode(urls)
            return
    try:
        execute(args)
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
