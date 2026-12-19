---
project: polymarket-tui
reviewed: 2026-12-19
---

# Who to tell

Byron, over Telegram, through the management operator. Nobody else.

## Who

| Who | For what | How | How soon |
| --- | --- | --- | --- |
| Byron | A package release; LIVE trading or a real order; a credential, a repo secret or the `pypi` environment; yanking a version on PyPI; turning the blog cron or the newsletter back on; a design change to the public site | Telegram, through the operator (`management/bin/tg`) | by severity, below |
| Nobody else | - | - | - |

`api-contract.yml` and `daily-short.yml` send their own failure message to Byron's Telegram
chat; that is the workflow speaking, not an escalation.

## How loud

Tier 3: nothing here is louder than SEV3 (management `docs/standard.md`).

| What happened | Severity | Who is told |
| --- | --- | --- |
| `api-contract.yml` is red: a live read the app uses changed or went away, and the fix needs a release | SEV3 | Byron once (the release is his ask), then on the daily board |
| A bad version is on PyPI | SEV3 | Byron once, then on the daily board |
| https://polymarket-tui.botsmith.dev/ is down and a `pages.yml` redeploy does not restore it | SEV3 | Byron once, then on the daily board |
| `blog-post.yml` fails at auth (the OAuth token is his) | SEV3 | Byron once, then on the daily board |

## What is not a reason to tell anyone

- A failed workflow that a re-run clears, a bad merge that a revert undoes, a site that a
  redeploy restores ([deploy.md](deploy.md#rollback)).
- An `api-contract.yml` failure fixed on `main` by a PR; only the release waits for him.
- Everything is fine. Healthy is silent.
