# ADR-007: Lazy Imports & Singleton Config Pattern

**Status:** Accepted  
**Date:** 2026-05-26

## Context

The project includes heavy dependencies that should not be loaded unless needed:
- `torch`, `whisper`, `audiocraft` — each 2-8GB
- `google-generativeai`, `google-api-python-client` — large SDKs
- `PIL`, `cv2`, `soundfile` — media processing libraries

Also, configuration is read from `config/agents.yaml` but must be accessible from all modules without circular imports.

## Decision

### Lazy Agent Imports
All 15 agent imports happen inside functions, not at module level:

```python
# orchestrator.py
def run(self):
    from .research_agent import ResearchAgent  # lazy
    from .script_agent import ScriptAgent      # lazy
```

### Singleton Config
```python
class Config:
    _instance: Config | None = None

    def __new__(cls, path=None):
        if cls._instance is not None and path is None:
            return cls._instance
        # ...
```

Cannot import `Config` at the top level — only instantiate when needed.
Must reset `_instance = None` between tests.

## Consequences

- ✅ `pytest` imports in <1s (no torch/cuda loading)
- ✅ Each agent only loads its dependencies on first use
- ✅ Config singleton avoids re-parsing YAML across all agents
- ⚠️ Must explicitly reset `Config._instance = None` in test teardown
- ⚠️ Lazy imports make type checking harder (pyright sees Optional[None])
