from __future__ import annotations

import asyncio
from dataclasses import asdict, dataclass

from .client import client, pad_cik

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"

_cache: dict | None = None
_cache_lock = asyncio.Lock()


@dataclass(frozen=True)
class CompanyMatch:
    cik: str
    ticker: str
    title: str
    score: float

    def to_dict(self) -> dict:
        return asdict(self)


async def _tickers() -> dict:
    global _cache
    if _cache is not None:
        return _cache
    async with _cache_lock:
        if _cache is not None:
            return _cache
        async with client() as http:
            r = await http.get(TICKERS_URL)
            r.raise_for_status()
            _cache = r.json()
        return _cache


def _score(query: str, ticker: str, title: str) -> float:
    q = query.lower().strip()
    t = ticker.lower()
    n = title.lower()
    if not q:
        return 0.0
    if q == t:
        return 100.0
    if q == n:
        return 95.0
    if t.startswith(q):
        return 80.0 - (len(t) - len(q)) * 0.5
    if n.startswith(q):
        return 70.0 - (len(n) - len(q)) * 0.05
    if q in t:
        return 60.0
    if q in n:
        return 40.0 - min(n.index(q), 30) * 0.5
    return 0.0


async def lookup_company(query: str, limit: int = 5) -> list[CompanyMatch]:
    if not query or not query.strip():
        return []
    data = await _tickers()
    matches: list[CompanyMatch] = []
    for entry in data.values():
        s = _score(query, entry["ticker"], entry["title"])
        if s > 0:
            matches.append(
                CompanyMatch(
                    cik=pad_cik(entry["cik_str"]),
                    ticker=entry["ticker"],
                    title=entry["title"],
                    score=s,
                )
            )
    matches.sort(key=lambda m: m.score, reverse=True)
    return matches[: max(1, min(limit, 25))]
