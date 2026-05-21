import re
from typing import Any

from pcfetch.scrapers.base import Scraper


class AliexpressScraper(Scraper):
    BASE_URL = "https://aliexpress.ru"
    SOURCE_NAME = "aliexpress"

    def search(self, query: str, **kwargs) -> list[dict[str, Any]]:
        url = f"{self.BASE_URL}/wholesale?SearchText={query}&sort=default&g=y"
        if kwargs.get("max_price"):
            url += f"&maxPrice={kwargs['max_price']}"
        if kwargs.get("min_price"):
            url += f"&minPrice={kwargs['min_price']}"
        html = self.fetch_html(url, cache_key=f"ae_search_{query}")
        return self._parse_list(html)

    def _parse_list(self, html: str) -> list[dict[str, Any]]:
        soup = self.parse_html(html)
        items = []
        seen = set()
        for card in soup.select(
            '[class*="product-snippet"], [class*="card-item"], '
            '[class*="SearchProduct"], [class*="_Card"], '
            '[class*="product"], article'
        ):
            result = self._parse_card(card)
            if result and result["name"] not in seen:
                seen.add(result["name"])
                items.append(result)
        for a in soup.select("a[href*='item']"):
            if len(items) > 30:
                break
            parent = a.find_parent(["div", "article"])
            if parent:
                result = self._parse_card(parent)
                if result and result["name"] not in seen:
                    seen.add(result["name"])
                    items.append(result)
        return items

    def _parse_card(self, tag) -> dict[str, Any] | None:
        name_el = (
            tag.select_one("a[class*='title']")
            or tag.select_one("a[class*='name']")
            or tag.select_one("[class*='product-name'] a")
            or tag.select_one("a[class*='product']")
            or tag.find("a")
        )
        price_el = (
            tag.select_one("[class*='price']")
            or tag.select_one("[class*='Price']")
            or tag.select_one("[class*='amount']")
            or tag.select_one("[class*='cost']")
        )
        if not name_el:
            return None
        name = name_el.get_text(strip=True)
        if not name or len(name) < 3:
            return None
        price = None
        if price_el:
            price = self.find_price(price_el.get_text(strip=True))
        href = name_el.get("href", "")
        link = href if href.startswith("http") else f"{self.BASE_URL}{href}" if href else ""
        return {
            "name": name[:200],
            "price": price,
            "currency": "RUB",
            "url": link,
            "source": self.SOURCE_NAME,
        }

    def get_product_details(self, url: str) -> dict[str, Any]:
        html = self.fetch_html(url, cache_key=f"ae_detail_{url}")
        soup = self.parse_html(html)
        result = {"url": url, "source": self.SOURCE_NAME}
        title_el = soup.select_one("h1") or soup.select_one("[class*='title']")
        if title_el:
            result["name"] = title_el.get_text(strip=True)
        price_el = (
            soup.select_one("[class*='price']")
            or soup.select_one("[class*='Price']")
            or soup.select_one("[class*='final']")
        )
        if price_el:
            result["price"] = self.find_price(price_el.get_text(strip=True))
        specs = {}
        for row in soup.select("[class*='specification'] tr, [class*='props'] li, [class*='attribute']"):
            cells = row.find_all(["td", "th", "span", "div"])
            texts = [c.get_text(strip=True) for c in cells if c.get_text(strip=True)]
            if len(texts) >= 2:
                specs[texts[0]] = " ".join(texts[1:])
        if specs:
            result["specs"] = specs
        return result
