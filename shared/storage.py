"""Local filesystem asset storage."""
import shutil
from pathlib import Path
from typing import Optional


class Storage:
    def __init__(self, base_dir: str | Path = "data"):
        self.base = Path(base_dir)
        self._ensure_dirs()

    def _ensure_dirs(self):
        for name in ("script", "scripts", "images", "audio", "videos", "subtitles", "final", "logs"):
            (self.base / name).mkdir(parents=True, exist_ok=True)

    def write(self, subdir: str, filename: str, content: bytes) -> str:
        path = self.base / subdir / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return str(path)

    def read(self, path: str) -> Optional[bytes]:
        p = Path(path)
        return p.read_bytes() if p.exists() else None

    def copy(self, src: str, dst_subdir: str, dst_name: str) -> str:
        dst = self.base / dst_subdir / dst_name
        shutil.copy2(src, dst)
        return str(dst)

    def exists(self, path: str) -> bool:
        return Path(path).exists()

    def url(self, path: str) -> str:
        return path
