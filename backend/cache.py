"""缓存模块 - 本地文件缓存带 TTL"""

import json
import time
from pathlib import Path

CACHE_DIR = Path(__file__).parent / ".cache"
CACHE_DIR.mkdir(exist_ok=True)


def _cache_path(key: str) -> Path:
    safe = key.replace("/", "_").replace("\\", "_")
    return CACHE_DIR / f"{safe}.json"


def get(key: str, ttl: int = 300) -> dict | list | None:
    path = _cache_path(key)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if time.time() - data["_ts"] > ttl:
            return None
        return data["value"]
    except (json.JSONDecodeError, KeyError):
        return None


def set(key: str, value: dict | list) -> None:
    path = _cache_path(key)
    data = {"_ts": time.time(), "value": value}
    path.write_text(json.dumps(data, ensure_ascii=False, default=str), encoding="utf-8")
