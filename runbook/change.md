---
project: polymarket-tui
reviewed: 2026-12-19
merge_rule: squash-merge when CI is green; a package release is Byron's ask
---

# How to make a change

A change is a PR, squash-merged when `ci.yml` is green. A merge never ships the package; what
it does ship, and how a release is cut, is in [deploy.md](deploy.md).

## Where to work

A branch or worktree off `main`, never a push straight to `main`. The app is
`src/polymarket_tui/` ([`CLAUDE.md`](../CLAUDE.md) "Architecture"), the site and blog are
`site/`, the Terraform left from the newsletter is `infra/newsletter/`. Read `docs/trading.md`
before touching `services/orders.py` or the order panel.

## Check before it goes up

```sh
uv run ruff check src/ tests/
uv run pytest -q
```

That is what `ci.yml` runs. For a change to the app, also drive it in an isolated tmux session
against the live APIs (`CLAUDE.md` "Verifying changes"). Never switch to LIVE or place or
cancel a real order unless Byron's request names it.

## Getting it in

Open a PR and squash-merge it once `ci.yml` is green ([loops.md](loops.md#calibration)). A
merge is live at once for `install.sh` users, deploys the site when it touches `site/**`, and
applies `infra/newsletter/**` through `newsletter.yml`. These wait for Byron: a package release
(version bump, tag, `gh release create`, `publish.yml`), a design change to the public site
nobody asked for, turning the blog cron or the newsletter back on, and any credential or repo
secret. Who to tell: [escalation.md](escalation.md).

## Things that are risky to change

- Anything that would put Polymarket credentials into CI. There are none, by design: no
  `POLYMARKET_*` secret exists in this repo, recordings run `SHORTS_MODE=anon`, and every
  workflow other than `publish.yml` and `newsletter.yml` has `contents: read` or only what it
  needs. Adding a funder or private key to Actions would turn a content pipeline into a trading
  account. Do not.
- The release version. `publish.yml` ships whatever `pyproject.toml` says; forgetting the bump
  makes the run fail at upload (PyPI rejects the duplicate) and a tag that does not match the
  version confuses the tap. Bump, commit, tag, release, in that order (`docs/releasing.md`).
- `newsletter.yml` and `infra/newsletter/backend.tf`. The state bucket has `prevent_destroy`;
  keep it. Applying locally breaks the audit trail the pipeline exists for.
- The Pages CNAME. It is owned by x402-services' Terraform. Anything under
  `polymarket-tui.botsmith.dev` inherits github.io's CAA records and ACM cannot issue a
  certificate, so any future API host must be a first-level name under the apex.
- The blog job's self-merge condition. It is what keeps an automated PR from shipping code;
  widening the allowed diff removes the only review on an unattended write to `main`.
