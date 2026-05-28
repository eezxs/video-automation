"""In-process task queue for agent orchestration."""
import logging
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable

log = logging.getLogger("queue")


@dataclass
class Task:
    name: str
    fn: Callable
    kwargs: dict = field(default_factory=dict)
    retries: int = 0
    max_retries: int = 3


class TaskQueue:
    def __init__(self):
        self._queue: deque[Task] = deque()
        self._results: dict[str, Any] = {}

    def enqueue(self, task: Task):
        self._queue.append(task)
        log.info(f"Enqueued: {task.name}")

    def run_all(self) -> dict[str, Any]:
        while self._queue:
            task = self._queue.popleft()
            for attempt in range(1, task.max_retries + 1):
                try:
                    result = task.fn(**task.kwargs)
                    self._results[task.name] = result
                    log.info(f"Done: {task.name}")
                    break
                except Exception as e:
                    log.warning(f"{task.name} attempt {attempt} failed: {e}")
                    if attempt == task.max_retries:
                        self._results[task.name] = None
                        log.error(f"{task.name} failed after {task.max_retries} attempts")
        return self._results
