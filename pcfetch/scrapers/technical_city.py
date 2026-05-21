import re
from typing import Any

from pcfetch.scrapers.base import Scraper


class TechnicalCityScraper(Scraper):
    BASE_URL = "https://technical.city"
    SOURCE_NAME = "technical.city"

    def search(self, query: str, **kwargs) -> list[dict[str, Any]]:
        return []

    def cpu_info(self, model: str) -> dict[str, Any]:
        slug = self._model_to_slug(model)
        url = f"{self.BASE_URL}/ru/cpu/{slug}"
        return self._parse_processor_page(url, model)

    def gpu_info(self, model: str) -> dict[str, Any]:
        slug = self._model_to_slug(model)
        url = f"{self.BASE_URL}/ru/video/{slug}"
        return self._parse_gpu_page(url, model)

    def compare_cpu(self, models: list[str]) -> list[dict[str, Any]]:
        return [self.cpu_info(m) for m in models]

    def compare_gpu(self, models: list[str]) -> list[dict[str, Any]]:
        return [self.gpu_info(m) for m in models]

    def _model_to_slug(self, model: str) -> str:
        slug = model.lower()
        slug = slug.replace(" ", "-")
        slug = re.sub(r"[^a-z0-9\-]", "", slug)
        return slug

    def _parse_processor_page(self, url: str, model: str) -> dict[str, Any]:
        try:
            html = self.fetch_html(url, cache_key=f"tc_cpu_{model}")
        except Exception:
            alt_slug = model.lower().replace(" ", "").replace("intel", "").replace("amd", "")
            alt_url = f"{self.BASE_URL}/ru/cpu/{alt_slug}"
            try:
                html = self.fetch_html(alt_url, cache_key=f"tc_cpu_{model}_alt")
            except Exception:
                return {"model": model, "error": "not found", "source": self.SOURCE_NAME}
        soup = self.parse_html(html)
        result = self._parse_specs(soup, model, "cpu")
        benches = self._parse_benchmarks(soup)
        if benches:
            result["benchmarks"] = benches
        return result

    def _parse_gpu_page(self, url: str, model: str) -> dict[str, Any]:
        try:
            html = self.fetch_html(url, cache_key=f"tc_gpu_{model}")
        except Exception:
            return {"model": model, "error": "not found", "source": self.SOURCE_NAME}
        soup = self.parse_html(html)
        result = self._parse_specs(soup, model, "gpu")
        benches = self._parse_benchmarks(soup)
        if benches:
            result["benchmarks"] = benches
        return result

    def _parse_specs(self, soup, model: str, ctype: str) -> dict[str, Any]:
        result = {"model": model, "type": ctype, "source": self.SOURCE_NAME, "specs": {}}
        for row in soup.select("table tr, [class*='specs'] tr, [class*='specification'] tr, [class*='table'] tr"):
            cells = row.find_all(["td", "th"])
            texts = [c.get_text(strip=True) for c in cells if c.get_text(strip=True)]
            if len(texts) >= 2:
                result["specs"][texts[0]] = texts[1]
        for item in soup.select(
            "[class*='spec-item'], [class*='param'], "
            "[class*='specs-item'], [class*='characteristic']"
        ):
            key_el = item.select_one("[class*='label']") or item.select_one("[class*='name']") or item.select_one("[class*='title']")
            val_el = item.select_one("[class*='value']") or item.select_one("[class*='val']") or item.select_one("[class*='desc']")
            if key_el and val_el:
                result["specs"][key_el.get_text(strip=True)] = val_el.get_text(strip=True)
        name_el = soup.select_one("h1") or soup.select_one("[class*='title']") or soup.select_one("[class*='heading']")
        if name_el:
            result["name"] = name_el.get_text(strip=True)
        return result

    def _parse_benchmarks(self, soup) -> list[dict[str, Any]]:
        benches = []
        for el in soup.select(
            "[class*='benchmark'], [class*='bench'], "
            "[class*='score'], [class*='rating']"
        ):
            name_el = el.select_one("[class*='name']") or el.select_one("[class*='title']") or el.find("strong")
            score_el = (
                el.select_one("[class*='value']")
                or el.select_one("[class*='score']")
                or el.select_one("[class*='number']")
                or el.find_all("span")[-1] if el.find_all("span") else None
            )
            if name_el and score_el:
                benches.append({
                    "name": name_el.get_text(strip=True),
                    "score": self.find_price(score_el.get_text(strip=True)),
                })
        return benches
