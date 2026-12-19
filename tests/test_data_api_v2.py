"""data-api v2 shapes, off real responses (2026-11-05), and the live contract.

v1 went 410 and nothing said so: the panes swallow fetch errors and every mocked
test kept passing. test_live_contract is the check that would have caught it. It
is marked `live`, stays out of the normal run, and runs daily in api-contract.yml.
"""

from __future__ import annotations

import json

import httpx
import pytest

from polymarket_tui.api.clob import ClobPublicClient
from polymarket_tui.api.data import BASE_URL, MAX_RANGE_SECONDS, DataApiClient
from polymarket_tui.models.portfolio import ActivityItem, Position

POSITION = {
    "proxy_wallet": "0xafd26fec8dd53547af5abc2b64d9492db4e1a9e9",
    "token_id": "27506633603111896292511900943419994727225522835567073486736117870219377801649",
    "condition_id": "0xadd1995ef49223fd953b3d7db29d6e4dafa7c1d4ad07abe7b537fb4df55ec990",
    "current_size": 5.0,
    "avg_price": 0.997,
    "entry_cost_usdc": 4.985,
    "total_cost_usdc": 4.985,
    "current_price": 0.9995,
    "current_value": 4.9975,
    "total_size": 5.0,
    "realized_pnl": 0.0,
    "unrealized_pnl": 0.0125,
    "percent_pnl": 0.2507,
    "status": "OPEN",
    "redeemable": False,
    "title": "Counter-Strike: TheChampionGG vs SANCTUM - Map 1 Winner",
    "slug": "cs2-thecha-snctm-2026-11-05-game1",
    "event_slug": "cs2-thecha-snctm-2026-11-05",
    "outcome": "SANCTUM",
    "outcome_index": 1,
    "end_date": "2026-11-05",
}

TRADE = {
    "proxy_wallet": "0xafd26fec8dd53547af5abc2b64d9492db4e1a9e9",
    "side": "BUY",
    "token_id": "61461785089231839643287655992285720821164560378443604184819151676568549975561",
    "condition_id": "0x4e89e7892da14b1e15c4030d9cd85e87aea91420fca4c32045f782746afb94b8",
    "size": 5.0,
    "price": 0.999,
    "timestamp": 1793902113,
    "title": "Counter-Strike: PENSIONERS vs PARTIZAN (BO1)",
    "slug": "cs2-pensio-prtzn-2026-11-05",
    "event_slug": "cs2-pensio-prtzn-2026-11-05",
    "outcome": "PARTIZAN",
    "outcome_index": 1,
    "name": "Felipe001",
    "pseudonym": "Aged-Overload",
}


def _client(handler) -> DataApiClient:
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url=BASE_URL)
    return DataApiClient(http)


def test_position_maps_the_fields_the_money_path_reads() -> None:
    pos = Position.model_validate(POSITION)
    # size is what the sell guard and the cash-out prefill compare against.
    assert pos.size == 5.0
    assert pos.asset == POSITION["token_id"]
    assert pos.cur_price == 0.9995
    assert pos.initial_value == 4.985
    assert pos.cash_pnl == 0.0125
    assert pos.percent_pnl == 0.2507
    assert pos.event_slug == "cs2-thecha-snctm-2026-11-05"


def test_one_null_amount_does_not_lose_the_row() -> None:
    assert Position.model_validate({**POSITION, "unrealized_pnl": None}).cash_pnl == 0.0


def test_trade_derives_usdc_because_the_feed_omits_it() -> None:
    item = ActivityItem.model_validate(TRADE)
    assert item.usdc_size == pytest.approx(4.995)
    assert item.proxy_wallet.startswith("0xafd2")
    assert item.trader == "Felipe001"


@pytest.mark.asyncio
async def test_positions_unwraps_the_envelope_and_asks_for_archived_winners() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"data": [POSITION], "pagination": {}})

    out = await _client(handler).positions("0xf")
    assert [p.size for p in out] == [5.0]
    assert seen[0].url.path == "/v2/positions"
    assert seen[0].url.params["include_archived"] == "true"
    assert seen[0].url.params["sort_by"] == "CURRENT_VALUE"


@pytest.mark.asyncio
async def test_market_trades_filters_by_condition() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"data": [TRADE]})

    assert len(await _client(handler).market_trades("0xabc")) == 1
    assert seen[0].url.path == "/v2/trades"
    assert seen[0].url.params["condition"] == "0xabc"


@pytest.mark.asyncio
async def test_user_pnl_reads_points_and_skips_an_unavailable_one() -> None:
    body = {
        "data": {
            "points": [
                {"timestamp": 100, "position_pnl": -5.5},
                {"timestamp": 200, "position_pnl": None},
            ]
        }
    }
    out = await _client(lambda _: httpx.Response(200, json=body)).user_pnl("0xf")
    assert [(p.t, p.p) for p in out] == [(100, -5.5)]


@pytest.mark.asyncio
async def test_a_retired_route_raises_rather_than_reading_as_empty() -> None:
    client = _client(lambda _: httpx.Response(410, json={"error": "retired"}))
    with pytest.raises(httpx.HTTPStatusError):
        await client.positions("0xf")


# -- price history (off real responses, 2026-12-19) ------------------------------

CLOSE_TS = 1730906261  # 2024-11-06 15:17:41+00
PAGE = {"limit": 10000, "offset": 0, "has_more": False, "next_cursor": None}


def _history(rows=None, pages=None):
    """A recording client: `rows` answers every request, `pages` answers in turn."""
    seen: list[dict[str, str]] = []
    queue = list(pages or [])

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v2/prices-history"
        seen.append(dict(request.url.params))
        body = queue.pop(0) if queue else {"data": list(rows or []), "pagination": PAGE}
        return httpx.Response(200, json=body)

    return _client(handler), seen


@pytest.mark.asyncio
async def test_history_reads_the_envelope_into_price_points() -> None:
    rows = [
        {"timestamp": 1797616800, "price": 0.0005, "resolution_seconds": 3600},
        {"timestamp": 1797620530, "price": 0.001, "resolution_seconds": 0},
    ]
    client, _ = _history(rows)
    out = await client.prices_history("tok", "1D")
    assert [(p.t, p.p) for p in out] == [(1797616800, 0.0005), (1797620530, 0.001)]


@pytest.mark.asyncio
async def test_history_without_anchor_sends_the_preset_and_a_bucket_width() -> None:
    expected = {
        "1H": ("1h", "60"),
        "6H": ("6h", "300"),
        "1D": ("1d", "1800"),
        "1W": ("1w", "10800"),
        "1M": ("1m", "43200"),
        "ALL": ("max", "43200"),
    }
    for key, (interval, bucket) in expected.items():
        client, seen = _history()
        await client.prices_history("tok", key)
        assert seen == [{"token_id": "tok", "interval": interval, "bucket_seconds": bucket}]


@pytest.mark.asyncio
async def test_history_all_ignores_anchor() -> None:
    # interval=max spans the lifetime regardless of market state - no ranges.
    client, seen = _history()
    await client.prices_history("tok", "ALL", end_ts=CLOSE_TS)
    assert seen == [{"token_id": "tok", "interval": "max", "bucket_seconds": "43200"}]


@pytest.mark.asyncio
async def test_history_anchored_day_is_one_range_with_no_bucket_width() -> None:
    # A sent width over an expired grain answers an empty page; the server
    # picks one that reaches an old window when none is sent.
    client, seen = _history()
    await client.prices_history("tok", "1D", end_ts=CLOSE_TS)
    assert seen == [{"token_id": "tok", "start": str(CLOSE_TS - 86_400), "end": str(CLOSE_TS)}]


@pytest.mark.asyncio
async def test_history_anchored_month_stitches_15d_chunks() -> None:
    client, seen = _history([{"timestamp": 1, "price": 0.5, "resolution_seconds": 0}])
    points = await client.prices_history("tok", "1M", end_ts=CLOSE_TS)
    assert len(seen) == 2
    for call in seen:
        assert int(call["end"]) - int(call["start"]) <= MAX_RANGE_SECONDS
    # chunks are contiguous and cover exactly the 30d window
    assert int(seen[0]["start"]) == CLOSE_TS - 2_592_000
    assert seen[0]["end"] == seen[1]["start"]
    assert int(seen[1]["end"]) == CLOSE_TS
    # the same sample returned in both chunks is deduped
    assert len(points) == 1


@pytest.mark.asyncio
async def test_history_follows_the_cursor_and_resends_the_query() -> None:
    # A cursor alone is a 400 (token_id and the window are still required).
    first = {
        "data": [{"timestamp": 100, "price": 0.4, "resolution_seconds": 60}],
        "pagination": {"limit": 1, "offset": 0, "has_more": True, "next_cursor": "abc"},
    }
    last = {"data": [{"timestamp": 160, "price": 0.5, "resolution_seconds": 0}], "pagination": PAGE}
    client, seen = _history(pages=[first, last])
    out = await client.prices_history("tok", "1H")
    assert [p.t for p in out] == [100, 160]
    assert "cursor" not in seen[0]
    assert seen[1] == {"token_id": "tok", "interval": "1h", "bucket_seconds": "60", "cursor": "abc"}


@pytest.mark.asyncio
async def test_history_on_a_retired_route_raises_rather_than_reading_as_empty() -> None:
    client = _client(lambda _: httpx.Response(410, json={"error": "gone"}))
    with pytest.raises(httpx.HTTPStatusError):
        await client.prices_history("tok", "1D")


@pytest.mark.live
@pytest.mark.asyncio
async def test_live_contract() -> None:
    """Every read the app makes, against the real API, for an active wallet off
    the live feed: each route answers, and parsed rows carry the fields we use.
    A rename that parses to a default is the failure mode, so values are checked."""
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=30) as http:
        client = DataApiClient(http)
        feed = (await http.get("/trades", params={"limit": 1})).raise_for_status().json()["data"]
        condition, wallet = feed[0]["condition_id"], feed[0]["proxy_wallet"]

        trades = await client.market_trades(condition, limit=5)
        assert trades and all(t.size > 0 and t.proxy_wallet and t.asset for t in trades)

        open_rows = await client.positions(wallet, limit=20)
        assert all(p.asset and p.condition_id and p.size > 0 for p in open_rows)

        closed = await client.closed_positions(wallet, limit=20)
        assert all(c.asset and c.timestamp for c in closed)

        activity = await client.activity(wallet, limit=5)
        assert activity and all(a.type and a.timestamp for a in activity)

        assert await client.portfolio_value(wallet) is not None
        stats = await client.profile_stats(wallet)
        assert stats.markets_traded is not None
        assert stats.volume is not None and stats.profit is not None

        pnl = await client.user_pnl(wallet)
        assert pnl and all(p.t for p in pnl)


async def _busiest_open_token() -> str:
    async with httpx.AsyncClient(timeout=30) as web:
        markets = (
            (
                await web.get(
                    "https://gamma-api.polymarket.com/markets",
                    params={
                        "limit": 1,
                        "active": "true",
                        "closed": "false",
                        "order": "volume24hr",
                        "ascending": "false",
                    },
                )
            )
            .raise_for_status()
            .json()
        )
    return json.loads(markets[0]["clobTokenIds"])[0]


@pytest.mark.live
@pytest.mark.asyncio
async def test_live_order_book() -> None:
    """The CLOB read behind the order book, for the same market."""
    clob = ClobPublicClient()
    try:
        book = await clob.order_book(await _busiest_open_token())
    finally:
        await clob.aclose()
    assert book.bids or book.asks


@pytest.mark.live
@pytest.mark.asyncio
async def test_live_price_history() -> None:
    """The call behind every price chart, for the most traded open market: the
    route answers and the series has real prices. The CLOB route went 410 on
    2026-12-11 and the charts were empty for eight days before anyone looked.
    1W, 1M and ALL must each carry a point: they read the permanent grains, and
    a market picked by volume has traded this week. The short windows are only
    asked to answer, since an hour without a trade is an honest empty page."""
    token = await _busiest_open_token()
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=30) as http:
        client = DataApiClient(http)
        for key in ("1W", "1M", "ALL"):
            points = await client.prices_history(token, key)
            assert points, f"{key}: no points for an active market"
            assert all(p.t > 0 and 0 <= p.p <= 1 for p in points), key
            assert [p.t for p in points] == sorted(p.t for p in points), key
        for key in ("1H", "6H", "1D"):
            await client.prices_history(token, key)
        # The anchored path a closed market takes, over a window that has data.
        anchored = await client.prices_history(token, "1W", end_ts=points[-1].t + 1)
        assert anchored, "anchored 1W: no points"
