from __future__ import annotations

import os

import httpx

SEC_USER_AGENT_ENV = "SEC_USER_AGENT"
_FALLBACK_UA = "mcp-macroscope research-client contact@example.com"


def user_agent() -> str:
    return os.environ.get(SEC_USER_AGENT_ENV, "").strip() or _FALLBACK_UA


def client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        headers={
            "User-Agent": user_agent(),
            "Accept": "application/json",
            "Accept-Encoding": "gzip, deflate",
        },
        timeout=httpx.Timeout(30.0, connect=10.0),
        follow_redirects=True,
    )


def pad_cik(cik: int | str) -> str:
    return str(cik).strip().lstrip("0").zfill(10)
