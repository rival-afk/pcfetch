import json
import re
from typing import Any

from pcfetch.scrapers.base import Scraper


class PCBuildsScraper(Scraper):
    BASE_URL = "https://pc-builds.com"
    SOURCE_NAME = "pc-builds"

    CATEGORY_MAP = {
        "cpu": "processors",
        "gpu": "graphics-cards",
    }

    def search(self, query: str, **kwargs) -> list[dict[str, Any]]:
        return []

    def cpu_info(self, model: str) -> dict[str, Any]:
        slug = self._model_to_slug(model)
        url = f"{self.BASE_URL}/ru/{self.CATEGORY_MAP['cpu']}/{slug}"
        return self._parse_benchmark_page(url, model, "cpu")

    def gpu_info(self, model: str) -> dict[str, Any]:
        slug = self._model_to_slug(model)
        url = f"{self.BASE_URL}/ru/{self.CATEGORY_MAP['gpu']}/{slug}"
        return self._parse_benchmark_page(url, model, "gpu")

    def compare_cpu(self, models: list[str]) -> list[dict[str, Any]]:
        results = [self.cpu_info(m) for m in models]
        return results

    def compare_gpu(self, models: list[str]) -> list[dict[str, Any]]:
        results = [self.gpu_info(m) for m in models]
        return results

    def _model_to_slug(self, model: str) -> str:
        slug = model.lower()
        slug = slug.replace(" ", "-")
        slug = re.sub(r"[^a-z0-9\-]", "", slug)
        return slug

    def _parse_benchmark_page(self, url: str, model: str, ctype: str) -> dict[str, Any]:
        try:
            html = self.fetch_html(url, cache_key=f"pcb_{ctype}_{model}")
        except Exception:
            return {"model": model, "error": "not found", "source": self.SOURCE_NAME}
        soup = self.parse_html(html)
        result = {
            "model": model,
            "type": ctype,
            "source": self.SOURCE_NAME,
            "specs": {},
            "benchmarks": [],
            "ratings": {},
        }
        name_el = soup.select_one("h1") or soup.select_one("[class*='title']")
        if name_el:
            result["name"] = name_el.get_text(strip=True)
        for row in soup.select("table tr, [class*='specs'] tr, [class*='table'] tr"):
            cells = row.find_all(["td", "th"])
            texts = [c.get_text(strip=True) for c in cells if c.get_text(strip=True)]
            if len(texts) >= 2:
                result["specs"][texts[0]] = " ".join(texts[1:])
        for el in soup.select("[class*='benchmark'], [class*='bench'], [class*='score']"):
            text = el.get_text(strip=True)
            score = self.find_price(text)
            if score is not None:
                name = text[:50]
                result["benchmarks"].append({"name": name, "score": score})
        rating_el = soup.select_one("[class*='rating']")
        if rating_el:
            result["ratings"]["overall"] = rating_el.get_text(strip=True)
        # price-performance data
        for script in soup.select("script"):
            if not script.string:
                continue
            if "window.__INITIAL_STATE__" in script.string:
                try:
                    match = re.search(r"window\.__INITIAL_STATE__\s*=\s*({.*?});", script.string, re.DOTALL)
                    if match:
                        data = json.loads(match.group(1))
                        if "product" in data:
                            prod = data["product"]
                            if "prices" in prod:
                                result["prices"] = prod["prices"]
                            if "benchmarks" in prod:
                                for b in prod["benchmarks"]:
                                    result["benchmarks"].append(b)
                except Exception:
                    pass
        return result

    def cpu_bottleneck(self, cpu_model: str, gpu_model: str) -> dict[str, Any]:
        cpu_slug = self._model_to_slug(cpu_model)
        gpu_slug = self._model_to_slug(gpu_model)
        url = f"{self.BASE_URL}/ru/bottleneck-calculator/{cpu_slug}/{gpu_slug}"
        try:
            html = self.fetch_html(url, cache_key=f"pcb_bn_{cpu_model}_{gpu_model}")
        except Exception:
            return {"error": "not found"}
        soup = self.parse_html(html)
        result = {"cpu": cpu_model, "gpu": gpu_model}
        bottleneck_el = soup.select_one("[class*='bottleneck'], [class*='result'], [class*='percent']")
        if bottleneck_el:
            result["bottleneck"] = bottleneck_el.get_text(strip=True)
        for resolution in soup.select("[class*='resolution'], [class*='res']"):
            label = resolution.get_text(strip=True)
            items = {}
            for row in resolution.select("tr, [class*='row'], [class*='item']"):
                cells = row.find_all(["td", "span", "div"])
                texts = [c.get_text(strip=True) for c in cells if c.get_text(strip=True)]
                if len(texts) >= 2:
                    items[texts[0]] = texts[1]
            result[label] = items
        return result
