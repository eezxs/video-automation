# ADR-002: LLM Strategy — Gemini 2.0 Flash Primary, Ollama/Qwen3 Fallback

**Status:** Accepted  
**Date:** 2026-05-26

## Context

Research and script agents need an LLM for trend analysis and script generation. Options:
1. OpenAI GPT-3.5/4 — paid API
2. Google Gemini 2.0 Flash — free tier (1500 req/day)
3. Ollama with local Qwen3 — fully offline, no API key required

## Decision

**Primary:** Gemini 2.0 Flash via `google-generativeai` SDK
**Fallback:** Ollama running Qwen3 or Llama 3 locally at `http://127.0.0.1:11434`

Implemented in `shared/llm.py`:

```python
class LLMFactory:
    def get_model(self, model_name="gemini-2.0-flash"):
        try:
            return self._init_gemini(model_name)
        except PermanentError:
            return self._init_ollama()
```

## Consequences

- ✅ 1500 free requests/day with Gemini — enough for 1000+ videos/month
- ✅ Ollama fallback works without internet or API key
- ✅ Identical API interface (`generate_content()`) for both backends
- ⚠️ Ollama requires local installation + model download (~4GB for Qwen3)
