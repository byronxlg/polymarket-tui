"""Async client for CLOB public REST reads (no auth needed for books).

Price history is not here: the CLOB routes went 410 on 2026-12-11 and the
series is read from the Data API (api/data.py, prices_history).
"""

from __future__ import annotations

from typing import Any

import httpx

from polymarket_tui.models.market import OrderBook

BASE_URL = "https://clob.polymarket.com"

class ClobPublicClient:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._http = client or httpx.AsyncClient(
            base_url=BASE_URL,
            timeout=15.0,
            http2=True,
            headers={"User-Agent": "polymarket-tui/0.1"},
        )

    async def aclose(self) -> None:
        await self._http.aclose()

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        resp = await self._http.get(path, params=params)
        resp.raise_for_status()
        return resp.json()

    async def order_book(self, token_id: str) -> OrderBook:
        data = await self._get("/book", {"token_id": token_id})
        return OrderBook.model_validate(data)
