---
project: polymarket-tui
reviewed: 2026-12-19
---

# How to tell it's working

Every command runs from anywhere with `gh` signed in; nothing else needs a login.

| id | check | healthy | where |
| --- | --- | --- | --- |
| H1 | `curl -s https://pypi.org/pypi/polymarket-tui/json \| jq -r .info.version` against `gh release view -R byronxlg/polymarket-tui --json tagName -q .tagName` | the same version (the tag carries a leading `v`) | PyPI, GitHub |
| H2 | `gh api repos/byronxlg/homebrew-tap/contents/Formula/polymarket-tui.rb -H 'Accept: application/vnd.github.raw' \| rg -m1 'url '` | the sdist url names the H1 version; up to a day behind a release is normal | GitHub |
| H3 | `gh run list -R byronxlg/polymarket-tui --workflow ci.yml --branch main --limit 1` | `success` | GitHub |
| H4 | `gh run list -R byronxlg/polymarket-tui --workflow api-contract.yml --limit 1` | `success`, started within the last 2 days | GitHub |
| H5 | `for u in 'https://gamma-api.polymarket.com/events?limit=1' 'https://data-api.polymarket.com/v2/trades?limit=1' https://clob.polymarket.com/time; do curl -s -o /dev/null -w '%{http_code}\n' "$u"; done` | `200` three times | anywhere |
| H6 | `curl -s -o /dev/null -w '%{http_code}\n' https://polymarket-tui.botsmith.dev/` | `200` | anywhere |
| H7 | `gh api repos/byronxlg/polymarket-tui/compare/$(gh release view -R byronxlg/polymarket-tui --json tagName -q .tagName)...main -q '.files[].filename \| select(startswith("src/"))'` | no output: nothing in `src/` is merged and unreleased. Output means `pip` and `brew` users lack what `main` has | GitHub |
| H8 | `gh workflow list -R byronxlg/polymarket-tui --all` | every workflow `active` except `Daily short` (`disabled_manually` since 2026-08-14); no `disabled_inactivity` | GitHub |

Healthy is silent. Only H4 speaks for itself (`api-contract.yml` sends a Telegram message when
it fails); the rest are read at the weekly review.

## What H4 covers

| Action | Check that needs no user | What it cannot prove |
| --- | --- | --- |
| A price chart draws | `test_live_price_history` in `api-contract.yml`, daily: `DataApiClient.prices_history` for the most traded open market answers 200 on all six intervals, with at least one point in order and priced 0 to 1 on 1W, 1M and ALL, and on a 7-day anchored window | that the chart renders in a terminal; that the short intervals have points (an hour without a trade is empty) |
| The order book shows | `test_live_order_book` in `api-contract.yml`, daily: `ClobPublicClient.order_book` for the same market parses with at least one level | the websocket feed that keeps it current |
| Portfolio, profiles and trades fill | `test_live_contract` in `api-contract.yml`, daily: every Data API read for an active wallet answers and the parsed rows carry the fields used | the signed-in views (balances, open orders); nothing in CI holds a wallet key, by design |
| Browse, search and comments load | none: found when someone uses it. Gamma has not retired a route the app uses; add a live read here when it announces one | |
| An order is placed or cancelled | none in CI, on purpose: it would need a wallet key in Actions (`change.md`, "Things that are risky to change"). The validation path is unit-tested | that the exchange accepts a real order |
