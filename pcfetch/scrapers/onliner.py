from typing import Any

from pcfetch.scrapers.base import Scraper


class OnlinerScraper(Scraper):
    BASE_URL = "https://catalog.onliner.by"
    SOURCE_NAME = "onliner"
    API_URL = "https://catalog.api.onliner.by"

    CATEGORY_SLUGS = {
        "cpu": "cpu",
        "gpu": "videocard",
        "ram": "memory",
        "storage": "hdd",
        "ssd": "ssd",
        "motherboard": "motherboard",
        "psu": "powersupply",
        "cooler": "cpu_cooler",
        "case": "computer_case",
        "monitor": "monitor",
    }

    def search(self, query: str, **kwargs) -> list[dict[str, Any]]:
        cat = kwargs.get("category", "")
        slug = self.CATEGORY_SLUGS.get(cat, "")
        if not slug:
            slug = cat
        url = f"{self.API_URL}/search/{slug}"
        resp = self.client.get(url, params={"query": query})
        if resp.status_code == 404:
            return []
        resp.raise_for_status()
        data = resp.json()
        return self._parse_products(data)

    def search_category(self, category: str, **kwargs) -> list[dict[str, Any]]:
        slug = self.CATEGORY_SLUGS.get(category)
        if not slug:
            return []
        url = f"{self.API_URL}/search/{slug}"
        query = kwargs.get("query", "")
        params = {"query": query} if query else {}
        resp = self.client.get(url, params=params)
        if resp.status_code == 404:
            return []
        resp.raise_for_status()
        data = resp.json()
        return self._parse_products(data)

    def _parse_products(self, data: dict) -> list[dict[str, Any]]:
        items = []
        products = data.get("products", [])
        if isinstance(products, dict):
            products = products.get("total", {}).get("items", [])
        for p in products if isinstance(products, list) else []:
            item = self._extract_product(p)
            if item:
                items.append(item)
        return items

    def _extract_product(self, p: dict) -> dict[str, Any] | None:
        try:
            name = p.get("full_name", p.get("name", ""))
            prices = p.get("prices", {})
            price_min = prices.get("price_min", {})
            amount_str = price_min.get("amount", "0")
            try:
                amount = float(amount_str)
            except (ValueError, TypeError):
                amount = 0
            return {
                "name": name,
                "price": amount,
                "currency": "BYN",
                "url": p.get("html_url", p.get("url", "")),
                "source": self.SOURCE_NAME,
                "in_stock": amount > 0,
                "specs": p.get("extended", {}),
            }
        except Exception:
            return None

    def _parse_catalog(self, soup) -> list[dict[str, Any]]:
        items = []
        for card in soup.select(
            '[class*="schema-product"], [class*="product"], '
            '[class*="catalog-item"], [class*="card"]'
        ):
            name_el = (
                card.select_one("[class*='title'] a")
                or card.select_one("[class*='name'] a")
                or card.select_one("a[class*='title']")
                or card.select_one("a")
            )
            price_el = (
                card.select_one("[class*='price']")
                or card.select_one("[class*='Price']")
                or card.select_one("[class*='cost']")
            )
            if name_el:
                link = name_el.get("href", "")
                price = None
                if price_el:
                    price = self.find_price(price_el.get_text(strip=True))
                items.append({
                    "name": name_el.get_text(strip=True),
                    "price": price,
                    "currency": "BYN",
                    "url": link,
                    "source": self.SOURCE_NAME,
                })
        return items
