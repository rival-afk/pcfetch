import re
import time
from abc import ABC, abstractmethod
from typing import Any

import httpx
from bs4 import BeautifulSoup

from pcfetch.cache import get as cache_get, set as cache_set


class Scraper(ABC):
    BASE_URL = ""
    SOURCE_NAME = ""
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    }

    def __init__(self, delay: float = 0.5, cache_ttl: int = 600):
        self.delay = delay
        self.cache_ttl = cache_ttl
        self.client = httpx.Client(headers=self.HEADERS, follow_redirects=True, timeout=30)

    def fetch_html(self, url: str, cache_key: str = "") -> str:
        key = cache_key or f"html_{url}"
        cached = cache_get(key, self.cache_ttl)
        if cached:
            return cached["html"]
        resp = self.client.get(url)
        resp.raise_for_status()
        html = resp.text
        cache_set(key, {"html": html, "url": url})
        time.sleep(self.delay)
        return html

    def parse_html(self, html: str) -> BeautifulSoup:
        return BeautifulSoup(html, "html.parser")

    def find_price(self, text: str) -> float | None:
        nums = re.findall(r"[\d\s]+[.,]?\d*", text.replace("\xa0", " "))
        for n in nums:
            cleaned = n.strip().replace(" ", "").replace(",", ".")
            try:
                return float(cleaned)
            except ValueError:
                continue
        return None

    @abstractmethod
    def search(self, query: str, **kwargs) -> list[dict[str, Any]]:
        ...

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
