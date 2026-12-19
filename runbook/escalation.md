---
project: polymarket-tui
reviewed: 2026-12-20
---

# Who to tell

Byron, over Telegram, and nobody else. Whether he is told nothing, told after, asked first or
handed the thing depends on how bad a mistake in the next action would be, not on how alarming
the symptom looks. The graded rows for this repo are in [loops.md](loops.md#calibration).

## Who

| Who | For what | How | How soon |
| --- | --- | --- | --- |
| Byron | Steps 2 to 4 of the ladder below | Telegram, through the operator (`management/bin/tg`); `api-contract.yml` and `daily-short.yml` also send their own failure message to the same chat, which is the workflow speaking, not an escalation | by step and severity, below |
| Nobody else | - | - | - |

## The ladder

Grade the next action, not the symptom: the worst of undo, reach and stakes decides (G0 to G3).

| Step | The action is | Here that means | What Byron gets |
| --- | --- | --- | --- |
| 1. Act | G0 or G1: nothing outside changes, or it is cheap to undo; or a grant that says unasked | Read run logs, run H1 to H8 ([health-check.md](health-check.md)), probe the endpoint ([diagnose.md](diagnose.md#polymarket-removed-or-changed-an-endpoint-the-app-reads)), open the fix PR and the version bump PR (opening is not releasing) | nothing; the PR and the Actions history |
| 2. Act, then tell | G2, or G3 with a grant in Calibration | Re-run a failed workflow, `gh workflow run pages.yml` ([site](diagnose.md#the-site-is-down-or-stale)), `gh workflow enable api-contract.yml` ([daily contract](diagnose.md#the-daily-contract-stopped-running)), `gh workflow run bump.yml -R byronxlg/homebrew-tap` ([release](diagnose.md#a-release-did-not-reach-pypi-or-homebrew)), revert a bad merge ([rollback](deploy.md#rollback)); squash-merge a fix PR once `ci.yml` is green (merge grant 2026-10-08) | one line after: what broke, what was done, how to undo it |
| 3. Ask first | G2 or G3 with no grant | A package release or the patch version that ships a fix already on `main` (H7 prints files); a design change to the public site nobody asked for; any restore step not written in diagnose.md | one ask, shaped as below; work that does not hang on the answer carries on |
| 4. His alone | the floor | Switching the app to LIVE or placing or cancelling a real order; a credential, repo secret or the `pypi` environment; yanking a version on PyPI ([rollback](deploy.md#rollback)); turning the blog cron or the newsletter back on; pushing straight to `main`; a local `terraform apply`; spending; retiring the project | evidence and the one decision; the operator never does it, reply or no reply |

## What moves an action up a step

- The cause is not known, or the runbook step was tried and did not work.
- The fix is not written in [diagnose.md](diagnose.md).
- The same failure for the third time in 30 days: step 2 at least, even when step 1 fixed it.
- Many small actions adding up: the fourth revert or redeploy in one incident is asked, not done.
- A merge is live at once for `install.sh` users and the site, and `infra/newsletter/**`
  applies through `newsletter.yml`: the step 2 line says so.

## What an ask says

One decision per message, in this order:

1. The decision, answerable in a word.
2. What happens on yes and on no, and whether each can be undone.
3. How sure the operator is of the cause, and what it has not checked.
4. How it got here: what was seen and what was already tried.
5. One link to check it without trusting the operator (the run, the issue, the page).
6. What happens with no reply. That is always the safe side: nothing at step 3 or 4 is done
   because time ran out.

> NEED tui Release 0.1.3? Yes: pip and brew users get the fixed price charts, and a version
> cannot be re-uploaded. No: they stay on 0.1.2 and charts stay empty; the PR stays open. Sure
> of the cause: Polymarket removed `/prices-history` (410); #271 moved the app to the new route,
> not yet released. Seen: `api-contract.yml` red 2026-12-11, fixed on `main` 2026-12-19, H7
> lists files. Check: https://github.com/byronxlg/polymarket-tui/pull/272 . No reply: nothing
> is released.

## How loud, and how often again

Tier 3: nothing here is louder than SEV3. Each row is a check or a diagnose.md entry; the
re-ask cadence is the fleet's (management `docs/authority.md` "Escalation").

| What happened | Severity | First line | Again |
| --- | --- | --- | --- |
| `api-contract.yml` is red: a live read the app uses changed or went away, and the fix needs a release ([H4](health-check.md), [diagnose](diagnose.md#polymarket-removed-or-changed-an-endpoint-the-app-reads)) | SEV3 | once (the workflow's own line, then the operator's ask for the release) | the daily board; an ask is parked after 48 h |
| A bad version is on PyPI ([H1](health-check.md), [diagnose](diagnose.md#a-release-did-not-reach-pypi-or-homebrew)) | SEV3 | once, by the operator | the daily board; an ask is parked after 48 h |
| https://polymarket-tui.botsmith.dev/ is down and a `pages.yml` redeploy does not restore it ([H6](health-check.md), [diagnose](diagnose.md#the-site-is-down-or-stale)) | SEV3 | once, by the operator | the daily board; an ask is parked after 48 h |
| `blog-post.yml` fails at auth (the OAuth token is his) | SEV3 | once, by the operator | the daily board; an ask is parked after 48 h |

## What is not a reason to tell anyone

- Anything at step 1.
- A failed workflow that a re-run clears, a bad merge that a revert undoes, a site that a
  redeploy restores ([deploy.md](deploy.md#rollback)).
- An `api-contract.yml` failure fixed on `main` by a PR; only the release waits for him.
- Everything is fine. Healthy is silent.

## Is it working

Read at the weekly fleet review, from the Telegram outbox and the repo's issues:

| Count | Acts when |
| --- | --- |
| Asks sent, and how many got a yes | the same ask answered yes three times: propose the looser row |
| Step 2 actions that had to be undone | one: tighten the row to step 3 |
| `api-contract.yml` failure lines that were not a real change | any: fix the check |
| Time from a Polymarket change to the first line, against time to harm | longer than the daily run allows: the failure needs its own signal |
