from __future__ import annotations

import pytest

from mcp_macroscope.edgar import lookup as lookup_mod
from mcp_macroscope.edgar.lookup import lookup_company


@pytest.fixture(autouse=True)
def _reset_cache():
    lookup_mod._cache = None
    yield
    lookup_mod._cache = None


@pytest.mark.asyncio
async def test_lookup_by_ticker_exact():
    results = await lookup_company("NVDA", limit=3)
    assert results, "expected at least one match for NVDA"
    top = results[0]
    assert top.ticker.upper() == "NVDA"
    assert top.cik == "0001045810"
    assert len(top.cik) == 10
    assert "NVIDIA" in top.title.upper()


@pytest.mark.asyncio
async def test_lookup_by_name():
    results = await lookup_company("Tesla", limit=5)
    assert any(r.ticker.upper() == "TSLA" for r in results)


@pytest.mark.asyncio
async def test_lookup_empty_query():
    assert await lookup_company("") == []
    assert await lookup_company("   ") == []


@pytest.mark.asyncio
async def test_lookup_limit_clamped():
    results = await lookup_company("inc", limit=100)
    assert len(results) <= 25
