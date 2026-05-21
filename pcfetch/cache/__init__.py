import json
import os
import time
from pathlib import Path

CACHE_DIR = Path.home() / ".cache" / "pcfetch"
DEFAULT_TTL = 600


def _ensure_cache_dir():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)


def cache_key(prefix: str, *args) -> str:
    raw = "_".join(str(a).replace("/", "_").replace(" ", "_") for a in args if a)
    return f"{prefix}_{raw}" if raw else prefix


def get(key: str, ttl: int = DEFAULT_TTL) -> dict | None:
    path = CACHE_DIR / f"{key}.json"
    if not path.exists():
        return None
    if time.time() - path.stat().st_mtime > ttl:
        path.unlink(missing_ok=True)
        return None
    return json.loads(path.read_text())


def set(key: str, data: dict):
    _ensure_cache_dir()
    (CACHE_DIR / f"{key}.json").write_text(json.dumps(data, ensure_ascii=False, default=str))


def clear():
    _ensure_cache_dir()
    for f in CACHE_DIR.iterdir():
        f.unlink()
