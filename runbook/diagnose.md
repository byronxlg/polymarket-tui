---
project: polymarket-tui
reviewed: 2026-12-19
---

# How to find what's wrong

Nothing here is kept alive, so there is nothing to restart. Check ids are in
[health-check.md](health-check.md); who to tell is in [escalation.md](escalation.md).

## Polymarket removed or changed an endpoint the app reads

Seen twice: Data API v1 retired (410) 2026-11-02; CLOB `/prices-history` removed (410)
2026-12-11, every price chart empty until #271 on 2026-12-19. Panes swallow fetch errors, so the
sign is an empty pane or a red H4, never a crash.

1. `gh run list -R byronxlg/polymarket-tui --workflow api-contract.yml --limit 3`, then
   `gh run view <id> --log-failed`: the failing test names the read.
2. `curl -s -o /dev/null -w '%{http_code}\n' '<url from the log>'`. 410 or 404 is a removed
   route; 200 with a failing test is a changed shape.
3. Probe the live API for the replacement, move the client method in `src/polymarket_tui/api/`,
   rewrite the route in `docs/api-reference.md` (#271 is the worked example). A read with no
   live test gets one in `tests/test_data_api_v2.py` and a row in "What H4 covers".
4. `uv run pytest -q -m live -o addopts=""`, drive the app in tmux (CLAUDE.md), PR, merge on
   green `ci.yml`.
5. The merge fixes `install.sh` and `brew --HEAD` installs only: `main` is now ahead of the
   published version and H7 prints files. `pip` and the tap stay broken until a release, which
   is Byron's ask (`loops.md` "Calibration"): open the version bump PR, tell him once, leave it
   open. As of 2026-12-19 that PR is #272 (0.1.3), not yet released.

## A release did not reach PyPI or Homebrew

1. H1 disagrees: `gh run list -R byronxlg/polymarket-tui --workflow publish.yml --limit 3`, then
   `gh run view <id> --log-failed`. Fix on `main` and release a new patch version; PyPI never
   takes the same version twice, so do not retag.
2. H2 behind by more than a day: `gh workflow run bump.yml -R byronxlg/homebrew-tap`.
3. A bad version is out: `deploy.md` "Rollback". Yanking is Byron's ask.

## The site is down or stale

1. `gh run list -R byronxlg/polymarket-tui --workflow pages.yml --limit 3`. Merges made with
   `GITHUB_TOKEN` do not trigger it: `gh workflow run pages.yml -R byronxlg/polymarket-tui`.
2. A failed run: `gh run view <id> --log-failed`, fix in a PR or revert (`deploy.md` "Rollback").
3. Runs green and H6 still not 200: `dig +short polymarket-tui.botsmith.dev` should end at
   GitHub Pages. The CNAME is in x402-services' Terraform; fix it there.

## The daily contract stopped running

H4 older than 2 days, or H8 shows `disabled_inactivity` (GitHub disables crons after 60 days
without repo activity).

1. `gh workflow enable api-contract.yml -R byronxlg/polymarket-tui`, then
   `gh workflow run api-contract.yml -R byronxlg/polymarket-tui` and read the result.
2. Leave `daily-short.yml` and the blog cron off: both were stopped on purpose.
