# Changelog

All notable changes to polymarket-tui are documented here. This project follows
[semantic versioning](https://semver.org/).

## [0.1.3] - 2026-12-19

### Fixed
- Price charts draw again. Polymarket removed the CLOB price-history routes on
  2026-12-11 (410), which left every chart empty in 0.1.2. The series now comes
  from Data API v2.

## [0.1.2] - 2026-11-06

### Fixed
- Portfolio, profiles, market trades and the P&L strip work again. Polymarket
  retired Data API v1, `lb-api` and `user-pnl-api` (all 410), which left these
  screens empty in 0.1.1. The client now uses Data API v2.
- A signed price can no longer be silently rounded down to a coarser tick; the
  order is refused if the order API and the live book disagree.
- Ticks come from the live book, not a stale market snapshot.
- Confirm and sell amounts show every share digit, so a cash-out prefill is no
  longer blocked by its own rounding.
- A 502 or bracketed API text no longer crashes the app; closed positions no
  longer crash on a duplicate row.

### Added
- The order panel says whether an order fills now or rests on the book.
- Profile Active and Closed tabs, reading pop-outs for comments and rules, deeper
  order book levels, closed-market resolution.

### Changed
- Spacious list layouts, documented keybindings, and navigation fixes.

## [0.1.1] - 2026-07-07

### Fixed
- `CursorFollow`: the first cursor-follow is no longer suppressed on
  freshly-booted hosts (a `monotonic()`-from-boot edge case).

### Changed
- README now leads with an animated demo and PyPI/Python/license badges.
- PyPI page is discoverable: search keywords, trove classifiers, and sidebar
  links (Homepage, Repository, Issues, Changelog).

## [0.1.0] - 2026-07-06

Initial release, published to PyPI and installable via Homebrew
(`brew install byronxlg/tap/polymarket-tui`).

- Browse markets and events with live previews, categories, and search.
- Live order books and trade tape over WebSocket (REST snapshot fallback).
- Price charts across timeframes.
- Portfolio: positions, P&L, and activity for any funder address.
- Trader profiles and follow.
- Order placement, fully validated and signed, dry-run by default; LIVE is an
  explicit, confirmed opt-in. Every order/cancel is audited to a local JSONL.
- `--version` / `--help` on the CLI.
