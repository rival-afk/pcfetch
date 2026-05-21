from typing import Any
from urllib.parse import quote

from pcfetch.scrapers.base import Scraper


class DNSScraper(Scraper):
    BASE_URL = "https://www.dns-shop.ru"
    SOURCE_NAME = "dns-shop"

    CATEGORY_PATHS = {
        "cpu": "/catalog/17a8a01d16404e77/processory/",
        "gpu": "/catalog/17a8a01d16404e77/videokarty/",
        "ram": "/catalog/17a8a01d16404e77/operativnaya-pamyat/",
        "storage": "/catalog/17a8a01d16404e77/zhestkie-diski/",
        "ssd": "/catalog/17a8a01d16404e77/ssd-nakopiteli/",
        "motherboard": "/catalog/17a8a01d16404e77/materinskie-platy/",
        "psu": "/catalog/17a8a01d16404e77/bloki-pitaniya/",
        "cooler": "/catalog/17a8a01d16404e77/kulery/",
        "case": "/catalog/17a8a01d16404e77/korpusa/",
        "monitor": "/catalog/17a8a01d16404e77/monitory/",
    }

    def search(self, query: str, **kwargs) -> list[dict[str, Any]]:
        cat = kwargs.get("category", "")
        search_url = f"{self.BASE_URL}/search/?q={quote(query)}"
        if cat and cat in self.CATEGORY_PATHS:
            search_url += f"&category={self.CATEGORY_PATHS[cat]}"
        try:
            html = self.fetch_html(search_url, cache_key=f"dns_search_{query}_{cat}")
        except Exception:
            return []
        return self._parse_list(html)

    def search_category(self, category: str, **kwargs) -> list[dict[str, Any]]:
        path = self.CATEGORY_PATHS.get(category)
        if not path:
            return []
        url = f"{self.BASE_URL}{path}"
        page = kwargs.get("page", 1)
        if page > 1:
            url += f"page={page}/"
        try:
            html = self.fetch_html(url, cache_key=f"dns_cat_{category}_p{page}")
        except Exception:
            return []
        return self._parse_list(html)

    def _parse_list(self, html: str) -> list[dict[str, Any]]:
        soup = self.parse_html(html)
        items = []
        seen = set()
        for card in soup.select(
            "[class*='catalog-product'], [class*='product-card'], "
            "[class*='item'], article, [data-id]"
        ):
            name_el = (
                card.select_one("a[class*='link']")
                or card.select_one("a[class*='name']")
                or card.select_one("a[class*='title']")
                or card.select_one("a[href*='/product/']")
            )
            price_el = (
                card.select_one("[class*='price']")
                or card.select_one("[class*='Price']")
                or card.select_one("[class*='current']")
                or card.select_one("[class*='cost']")
            )
            if not name_el:
                continue
            name = name_el.get_text(strip=True)
            if not name or len(name) < 3 or name in seen:
                continue
            seen.add(name)
            price = None
            if price_el:
                price = self.find_price(price_el.get_text(strip=True))
            href = name_el.get("href", "")
            link = href if href.startswith("http") else f"{self.BASE_URL}{href}" if href else ""
            items.append({
                "name": name[:200],
                "price": price,
                "currency": "RUB",
                "url": link,
                "source": self.SOURCE_NAME,
            })
        return items

    def get_product_details(self, url: str) -> dict[str, Any]:
        try:
            html = self.fetch_html(url, cache_key=f"dns_detail_{url}")
        except Exception:
            return {"url": url, "source": self.SOURCE_NAME, "error": "not found"}
        soup = self.parse_html(html)
        result = {"url": url, "source": self.SOURCE_NAME}
        title_el = soup.select_one("h1") or soup.select_one("[class*='title']")
        if title_el:
            result["name"] = title_el.get_text(strip=True)
        price_el = (
            soup.select_one("[class*='price']")
            or soup.select_one("[class*='current-price']")
            or soup.select_one("[class*='Price']")
        )
        if price_el:
            result["price"] = self.find_price(price_el.get_text(strip=True))
        specs = {}
        for row in soup.select("[class*='characteristic'] tr, [class*='specs'] tr, [class*='props'] li"):
            cells = row.find_all(["td", "th", "span", "div"])
            texts = [c.get_text(strip=True) for c in cells if c.get_text(strip=True)]
            if len(texts) >= 2:
                specs[texts[0]] = " ".join(texts[1:])
        if specs:
            result["specs"] = specs
        return result
