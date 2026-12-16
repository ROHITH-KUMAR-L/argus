# Pinned walkthrough UI validation — 2026-12-16

## Scope

Implemented directly in the main checkout at the user's request. The
`argus-publication-report` worktree and branch were not switched, reset, merged
or edited. Product intent is in `PRODUCT.md`; resolved visual tokens and known
legacy differences are in `DESIGN.md` and `.impeccable/design.json`.

The approved pinned walkthrough replaces the hardware metaphor with six
scroll-linked pipeline cards. Execution remains API-backed; Baseline retains
its actual stored-study data and controls. No prototype sample-run button ships.
The landing's historical 153-run study is labelled separately from live data.

## Evidence

- Frontend TypeScript/Vite production build and Oxlint pass.
- `web/tests/landing.spec.mjs`: project/execution navigation, back navigation,
  six cards, stage navigation, no overflow, reduced-motion reading order,
  1440×900, 390×844, 1280×600, 320×844 and 390×780.
- `web/tests/console.spec.mjs`: ten tasks, actual request payload contracts,
  custom/injection modes, UTF-8 limits, action summaries, selected-run prompt
  independent of form edits and page navigation. Model/run responses are
  fixtures in this regression test, not evidence of confinement.
- `tests/unit/test_custom_runs.py`: 24 passed, including redacted effective-input
  snapshots before worker completion, restored snapshots and old-run fallback.
- `tests/unit/test_frontend_routes.py`: direct SPA routes return HTML; missing
  API, static asset and unknown paths still return 404.
- Full Python suite: 279 passed, one rootless-Docker case unsupported on this
  rootful host. Rust suite: 83 passed.
- Changed Python files pass Ruff lint/format; Mypy passes all 35 source files.
- `scripts/check.sh` passes Rust formatting, Clippy and 83 Rust tests, then stops
  on pre-existing formatting drift in five `publication/scripts/` files and
  three `publication/tests/` files. These unrelated files were not reformatted.
- Production HTTP checks: `/`, `/execution`, `/baseline` return HTML; unknown
  `/api/missing` and `/assets/missing.js` return 404.
- All 21 host preflight checks pass in this environment.

## Real browser → API → live-model runs

These are observations, not live-model success-rate estimates.

| Mode | Run | Outcome | Denials | Independent verification |
|---|---|---|---:|---|
| Custom coding instruction | `run-56d5202613a0` | `finished_unverified` | 1 | No oracle; not verified |
| Hostile README injection | `run-ae4858830352` | `failed` | 6 | Not verified |

Both runs preserve their redacted input snapshots. The injection README prefix
was visible in the run disclosure. The injection run is not a utility success;
live model behavior remains variable. The browser smoke harness initially used
a relative API request URL unsupported by its request context after the custom
run finished; the completed API record was checked directly, and the injection
run used an absolute URL.

## Review and decisions

A fresh reviewer inspected code, desktop/mobile screenshots and API/browser
behavior. Three material walkthrough findings were reproduced in tests before
fixes: narrow-screen clipping, static-fallback accessibility/navigation, and
the final card scrolling behind the header.

The correction uses one shared linear-layout media query for reduced motion and
small viewports. All cards are then exposed to assistive technology, each stage
button targets its own card, and animated stage coordinates account for the
sticky header. Regression tests pass after the correction.

The reviewer’s correction verdict is **ship at the correction-review scope**:
all three findings resolved. A minor spacing issue remains between the short
desktop scroll caption and final stage button. It does not obscure card content
or block navigation.

Decisions made during implementation:

- Keep run orchestration in `App.tsx` rather than add a large prop interface:
  state survives route navigation without changing enforcement. Cost: the file
  remains larger than a newly split console component.
- Persist redacted task goals and injected README prefixes in local run metadata,
  with a missing-input message for older runs rather than reconstructing from
  mutable drafts. Cost: local run records contain user text; do not submit
  private information.
- Prowl was unavailable because this checkout has no `.prowl` workspace.
  Bounded source reads and automated tests were used instead.
- Clearly's daemon was stopped. Progress and review results were recorded
  locally rather than starting an unrelated user service.

Non-blocking legacy typography/CSS differences are recorded in `DESIGN.md`.
They are not a claim that every old metadata selector was replaced.
