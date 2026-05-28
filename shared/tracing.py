"""Observability: structured logging, pipeline tracing, and performance metrics."""

import functools
import logging
import time
from contextvars import ContextVar

run_id_var: ContextVar[str] = ContextVar("run_id", default="")
span_stack_var: ContextVar[list] = ContextVar("span_stack", default=[])


def configure_logging(level: str = "INFO") -> None:
    fmt = "%(asctime)s [%(run_id)s] %(levelname)-7s %(name)-18s %(message)s"
    handler = logging.StreamHandler()
    handler.setFormatter(TraceFormatter(fmt))
    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    root.handlers.clear()
    root.addHandler(handler)


class TraceFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        rid = run_id_var.get()
        record.run_id = rid or "-"
        return super().format(record)


def set_run_id(rid: str) -> None:
    run_id_var.set(rid)


class Tracer:
    """Lightweight span-based tracer for pipeline steps."""

    def __init__(self):
        self.spans: list[dict] = []
        self._stack: list[dict] = []

    def start_span(self, name: str, tags: dict | None = None) -> dict:
        span = {
            "name": name,
            "tags": tags or {},
            "start": time.time(),
            "end": None,
            "duration_ms": None,
        }
        self._stack.append(span)
        return span

    def end_span(self) -> dict | None:
        if not self._stack:
            return None
        span = self._stack.pop()
        span["end"] = time.time()
        span["duration_ms"] = round((span["end"] - span["start"]) * 1000, 2)
        self.spans.append(span)
        return span

    def trace(self, name: str, tags: dict | None = None):
        """Decorator: wraps a function in a span."""
        def decorator(fn):
            @functools.wraps(fn)
            def wrapper(*args, **kw):
                self.start_span(name, tags)
                try:
                    return fn(*args, **kw)
                finally:
                    self.end_span()
            return wrapper
        return decorator

    def summary(self) -> dict:
        total = sum(s["duration_ms"] for s in self.spans if s["duration_ms"])
        return {
            "total_duration_ms": round(total, 2),
            "span_count": len(self.spans),
            "spans": self.spans,
        }


def time_fn(fn):
    """Simple decorator: logs function duration at debug level."""
    @functools.wraps(fn)
    def wrapper(*args, **kw):
        log = logging.getLogger(fn.__module__)
        start = time.time()
        try:
            return fn(*args, **kw)
        finally:
            elapsed = time.time() - start
            log.debug("%s took %.2fs", fn.__name__, elapsed)
    return wrapper


class Metrics:
    """In-memory metrics counter for pipeline operations."""

    def __init__(self):
        self.counts: dict[str, int] = {}
        self.timings: dict[str, list[float]] = {}

    def increment(self, key: str, by: int = 1) -> None:
        self.counts[key] = self.counts.get(key, 0) + by

    def record_time(self, key: str, seconds: float) -> None:
        self.timings.setdefault(key, []).append(seconds)

    def snapshot(self) -> dict:
        return {
            "counts": dict(self.counts),
            "timings": {
                k: {"avg_ms": round((sum(v) / len(v)) * 1000, 2), "count": len(v)}
                for k, v in self.timings.items()
            },
        }
