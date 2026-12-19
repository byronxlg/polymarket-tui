---
project: polymarket-tui
tier: 3
owner: byron
lifecycle: production
reviewed: 2026-12-14
---

# polymarket-tui runbook

Terminal client for Polymarket, shipped as a Python package (PyPI, Homebrew tap) with a static
landing page and a small content pipeline (a blog post, daily until stopped 2026-10-03, and an
on-demand short-video generator; the email newsletter was shut down 2026-11-05). Tier 3: nothing is kept alive. "Live" means people can get it:
`pip install polymarket-tui` and `brew install byronxlg/tap/polymarket-tui` resolve to the latest
release, and https://polymarket-tui.botsmith.dev/ serves. If everything below stopped, existing
installs keep working and no data is lost.

## Where it runs

Nothing runs on this Mac. The package lives on PyPI (published by GitHub Actions via Trusted
Publishing, no token stored) and is mirrored into the Homebrew tap
[byronxlg/homebrew-tap](https://github.com/byronxlg/homebrew-tap) by that repo's own daily
workflow. The landing page and blog are static files in `site/`, deployed to GitHub Pages behind
the `polymarket-tui.botsmith.dev` CNAME (the DNS record is in x402-services' Terraform, not here).
What remains in AWS ap-southeast-2 is in `infra/newsletter/` Terraform: the budget alerts, the
unused subscriber table and the state bucket. Content workflows run on GitHub Actions in this repo. The app itself talks to Polymarket's public APIs from the user's own
machine; there is no server in between.

## Objectives

| Indicator | Target | Window | Measured by |
| --- | --- | --- | --- |
| Latest GitHub release is on PyPI within 1 h of publishing | every release | per release | `curl -s https://pypi.org/pypi/polymarket-tui/json \| jq -r .info.version` equals `gh release view --json tagName` minus the `v` |
| https://polymarket-tui.botsmith.dev/ returns 200 | 99% of checks | 30 days | `curl -s -o /dev/null -w '%{http_code}' https://polymarket-tui.botsmith.dev/` |
| The Polymarket reads behind the portfolio, profiles, trades, price charts and the order book answer, with real values | daily | 7 days | `api-contract.yml` (`pytest -m live`), Telegram on failure; added after the Data API v1 retirement sat unnoticed from 2026-11-02 to 2026-11-05, price history and the book added 2026-12-19 after the CLOB price-history removal sat unnoticed from 2026-12-11. Gamma reads (browse, search, comments) are not in it |
| Each enabled scheduled workflow's last run is within 2x its cadence | every cron | 7 days (weekly review) | `gh run list --workflow <file> --limit 1` |

Recovery targets: RTO 14 days (projects.yaml `sla.restore`), RPO n/a. The only state this project
owns is the unused newsletter subscriber table (one row, Byron's own address, point-in-time
recovery on, `prevent_destroy`); nothing depends on it.

## Actions

What the app does for someone, and the check that goes red when it stops. Tier 3 carries no
`health-check.md`, so the table lives here; the checks are named by their test, not an `R` id.

| Action | Check that needs no user | What it cannot prove |
| --- | --- | --- |
| A price chart draws | `test_live_price_history` in `api-contract.yml`, daily: `DataApiClient.prices_history` for the most traded open market answers 200 on all six intervals, with at least one point in order and priced 0 to 1 on 1W, 1M and ALL, and on a 7-day anchored window | that the chart renders in a terminal; that the short intervals have points (an hour without a trade is empty) |
| The order book shows | `test_live_order_book` in `api-contract.yml`, daily: `ClobPublicClient.order_book` for the same market parses with at least one level | the websocket feed that keeps it current |
| Portfolio, profiles and trades fill | `test_live_contract` in `api-contract.yml`, daily: every Data API read for an active wallet answers and the parsed rows carry the fields used | the signed-in views (balances, open orders); nothing in CI holds a wallet key, by design |
| Browse, search and comments load | none: found when someone uses it. Gamma has not retired a route the app uses; add a live read here when it announces one | |
| An order is placed or cancelled | none in CI, on purpose: it would need a wallet key in Actions (`change.md`, "Things that are risky to change"). The validation path is unit-tested | that the exchange accepts a real order |

## Who is watching

Nobody off-host. Monitor kind is `ci-only`: the signals are the daily `api-contract.yml` (the app's
real reads against the live API, Telegram on failure), GitHub's own scheduled-workflow failure
email, the `Report failure to Telegram` step in `daily-short.yml`, and the weekly fleet review. `blog-post.yml` has no failure notification of its own. The blog cron was removed 2026-10-03 and `daily-short.yml` has been disabled since 2026-08-14, so the contract is the only
cron left in this repo. GitHub disables scheduled workflows after 60 days without
repo activity, and that applies to `api-contract.yml` too: nothing here would notice, and the daily blog commits that used to keep the repo
active are gone. Nothing checks that the site answers 200 or that the Homebrew
formula tracks PyPI between reviews.

## Files

| File | |
| --- | --- |
| [change.md](change.md) | How to make a change |
| [deploy.md](deploy.md) | How to release it |
| [escalation.md](escalation.md) | Who to tell |

Reference: [loops.md](loops.md) (what agents may do here).

Tier 3 does not carry `health-check.md`, `diagnose.md`, `dependencies.md` or `incidents/`. The
objectives table above is the health check; rollback is in `deploy.md`.

## Schedules

| What | Where it runs | When | Notes |
| --- | --- | --- | --- |
| API contract (`api-contract.yml`) | github-actions | `17 6 * * *` UTC, or dispatch | `uv run pytest -q -m live` against the real Polymarket APIs; Telegram on failure |
| Blog post (`blog-post.yml`) | github-actions | manual dispatch only; the daily `23 6 * * *` UTC cron was stopped 2026-10-03 at Byron's request | To resume, restore the `schedule:` trigger (the block is in the workflow's header comment). Claude Code writes a post from live Gamma data or `docs/blog-todo.md`, opens a PR, merges it if the diff is post-only, then dispatches `pages.yml`. When the cron was on, actual start times drifted hours past it; that is GitHub, not a fault |
| Landing page deploy (`pages.yml`) | github-actions | push to `main` touching `site/**`, or dispatch | GitHub Pages; most runs are the blog job's dispatch, because merges made with `GITHUB_TOKEN` do not trigger it |
| Daily short (`daily-short.yml`) | github-actions | `41 21 * * *` UTC | Disabled manually 2026-08-14 when short production moved to the manual AI-clip pipeline (#202). Renders an mp4 of the real TUI with `SHORTS_MODE=anon` and sends it to Telegram; re-enable with `gh workflow enable daily-short.yml` |
| Homebrew formula bump (`bump.yml`) | github-actions, repo `byronxlg/homebrew-tap` | `17 6 * * *` UTC | repoints the formula at the newest PyPI sdist; a release therefore reaches brew within about a day, or immediately with `gh workflow run bump.yml -R byronxlg/homebrew-tap` |
| Publish (`publish.yml`) | github-actions | on GitHub release published, or dispatch | tests, builds, uploads to PyPI |
| Remaining AWS Terraform (`newsletter.yml`) | github-actions | push to `main` under `infra/newsletter/**` (PRs plan only) | plan and apply in one run |

## Dashboards and logs

- Actions run history: https://github.com/byronxlg/polymarket-tui/actions ; per workflow
  `gh run list --workflow <file>.yml`.
- PyPI: https://pypi.org/project/polymarket-tui/ ; Homebrew tap runs:
  `gh run list -R byronxlg/homebrew-tap`.
- AWS Budgets emails at $3 and $5 monthly spend (account-wide, `infra/newsletter/budgets.tf`).
- Content log: `docs/marketing-log.md` records every outbound message; `docs/blog-todo.md`
  records shipped posts.
