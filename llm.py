# llm.py — Tavily search + Groq chat using openai/gpt-oss-20b and openai/gpt-oss-120b

from __future__ import annotations

import os
import time
from typing import Any

import streamlit as st
from groq import APIStatusError, Groq, RateLimitError
from tavily import TavilyClient

FAST = "openai/gpt-oss-20b"
SMART = "openai/gpt-oss-120b"


def _get_secret(name: str) -> str:
    try:
        val = st.secrets[name]
        if val:
            return str(val)
    except Exception:
        pass
    return os.environ.get(name, "")


@st.cache_resource(show_spinner=False)
def client() -> Groq:
    key = _get_secret("GROQ_API_KEY")
    if not key:
        st.error(
            "GROQ_API_KEY is not set. Locally: put it in .streamlit/secrets.toml. "
            "On Community Cloud: App settings -> Secrets."
        )
        st.stop()
    return Groq(api_key=key, max_retries=2)


@st.cache_data(ttl=1800, show_spinner=False)
def search_trusted_sources(query: str, district: str, domains: tuple[str, ...]) -> list[dict[str, Any]]:
    api_key = _get_secret("TAVILY_API_KEY")
    if not api_key:
        return []
    try:
        tavily = TavilyClient(api_key=api_key)
        resp = tavily.search(
            query=f"cattle beef farming {district} Punjab Pakistan {query}",
            search_depth="basic",
            include_domains=list(domains),
            max_results=4,
        )
        return resp.get("results", [])
    except Exception:
        return []


def complete(
    messages: list[dict[str, str]],
    model: str = FAST,
    temperature: float = 0.3,
    max_tokens: int = 650,
    **kwargs: Any,
) -> str:
    models_to_try = [model] if model != FAST else [FAST, SMART]
    last_exc: Exception | None = None

    for candidate in models_to_try:
        for attempt in range(3):
            try:
                resp = client().chat.completions.create(
                    model=candidate,
                    messages=messages,
                    temperature=temperature,
                    max_completion_tokens=max_tokens,
                    **kwargs,
                )
                return resp.choices[0].message.content or ""
            except RateLimitError as exc:
                last_exc = exc
                time.sleep(2 ** attempt)
            except APIStatusError as exc:
                if exc.status_code and 400 <= exc.status_code < 500 and exc.status_code != 429:
                    raise
                last_exc = exc
                time.sleep(2 ** attempt)

    raise RuntimeError(f"Groq completion failed: {last_exc}")