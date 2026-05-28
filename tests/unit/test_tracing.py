import logging
import time

from shared.tracing import (
    Metrics,
    Tracer,
    configure_logging,
    run_id_var,
    set_run_id,
    time_fn,
)


class TestTracer:
    def test_start_and_end_span(self):
        tracer = Tracer()
        tracer.start_span("test_span", {"key": "val"})
        time.sleep(0.01)
        result = tracer.end_span()
        assert result is not None
        assert result["name"] == "test_span"
        assert result["tags"]["key"] == "val"
        assert result["duration_ms"] > 0

    def test_end_span_empty_stack(self):
        tracer = Tracer()
        assert tracer.end_span() is None

    def test_nested_spans(self):
        tracer = Tracer()
        tracer.start_span("outer")
        tracer.start_span("inner")
        inner = tracer.end_span()
        outer = tracer.end_span()
        assert inner["name"] == "inner"
        assert outer["name"] == "outer"

    def test_summary(self):
        tracer = Tracer()
        tracer.start_span("a")
        _ = tracer.end_span()
        tracer.start_span("b")
        _ = tracer.end_span()
        sm = tracer.summary()
        assert sm["span_count"] == 2
        assert sm["total_duration_ms"] >= 0
        assert len(sm["spans"]) == 2

    def test_trace_decorator(self):
        tracer = Tracer()

        @tracer.trace("decorated_fn", {"type": "test"})
        def my_func(x: int) -> int:
            return x * 2

        result = my_func(5)
        assert result == 10
        assert len(tracer.spans) == 1
        assert tracer.spans[0]["name"] == "decorated_fn"


class TestMetrics:
    def test_increment(self):
        m = Metrics()
        m.increment("videos")
        m.increment("videos")
        assert m.counts["videos"] == 2

    def test_record_time(self):
        m = Metrics()
        m.record_time("edit", 1.5)
        m.record_time("edit", 2.5)
        snap = m.snapshot()
        assert snap["timings"]["edit"]["count"] == 2
        assert snap["timings"]["edit"]["avg_ms"] == 2000.0

    def test_snapshot_empty(self):
        m = Metrics()
        snap = m.snapshot()
        assert snap["counts"] == {}
        assert snap["timings"] == {}

    def test_snapshot_does_not_mutate(self):
        m = Metrics()
        m.increment("x")
        snap = m.snapshot()
        m.increment("x")
        assert snap["counts"]["x"] == 1
        assert m.counts["x"] == 2


class TestHelpers:
    def test_set_run_id(self):
        set_run_id("test123")
        assert run_id_var.get() == "test123"
        set_run_id("")

    def test_configure_logging(self):
        configure_logging("DEBUG")
        root = logging.getLogger()
        assert root.level == logging.DEBUG
        assert len(root.handlers) == 1

    def test_time_fn_decorator(self, caplog):
        caplog.set_level(logging.DEBUG)

        @time_fn
        def slow_func():
            time.sleep(0.01)
            return 42

        result = slow_func()
        assert result == 42
