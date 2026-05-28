"""Semantic and deterministic caching for agent outputs."""
import hashlib
import json
import os
import pickle
from pathlib import Path
from typing import Any

CACHE_DIR = Path(__file__).parent.parent / ".cache"


class Cache:
    def __init__(self, ttl_seconds: int = 14400):
        self.ttl = ttl_seconds
        CACHE_DIR.mkdir(exist_ok=True)

    def _key(self, data: Any) -> str:
        serialized = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode()).hexdigest()

    def _path(self, key: str) -> Path:
        return CACHE_DIR / key[:2] / key

    def get(self, data: Any) -> Any | None:
        path = self._path(self._key(data))
        if not path.exists():
            return None
        if self.ttl > 0 and (os.path.getmtime(path) - os.path.getctime(path)) > self.ttl:
            path.unlink(missing_ok=True)
            return None
        with open(path, "rb") as f:
            return pickle.load(f)

    def set(self, data: Any, result: Any):
        key = self._key(data)
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(result, f)
