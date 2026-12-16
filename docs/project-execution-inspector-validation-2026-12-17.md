# Focused Inspector validation — 2026-12-17

## Scope

Implemented directly on `main` after the user selected option 3 (Focused
Inspector) from the three Execution layout prototypes. The
`argus-publication-report` worktree and branch were not touched. The landing
walkthrough, Baseline view, backend contracts and run data were preserved.

Execution now separates **Task setup** from **Run evidence**. Run evidence groups
audit events into selectable action records beside a large detail pane, keeps
the raw audit view, and shows the selected run's captured prompt independently
of the editable draft. Producer status, authority decisions, worker-level
confinement denials and independent checks remain distinct.

## Automated evidence

- `npm --prefix web run build` and `npm --prefix web run lint` pass.
- `web/tests/action-records.spec.mjs` (Node): proposal → authorization → worker
  grouping; explicit-ID interleaving; orphan worker isolation; authority denial
  versus filesystem and syscall confinement denials and confinement setup
  failure; verified/unverified/cancelled/rejected outcomes; unmatched approval
  and unknown events kept visible while routine lifecycle telemetry stays out
  of the action list; duplicate pending proposals with different resources do
  not cross-bind; awaiting-worker and approval states.
- `web/tests/inspector.spec.mjs` (Playwright): completed/active/approval runs;
  Task setup ↔ Run evidence switching with draft, run and selected action
  preserved; prompt snapshot independent of a later draft; raw audit retained;
  enforcement details visible without opening raw JSON; new polled actions
  appear without resetting a manual selection; 18px prompt/prose and no visible
  text below 16px across setup, evidence, raw audit, approval and footer at
  1870/1440/935/390px; no horizontal overflow; narrow-width selection clears
  the sticky header and moves focus to the pane.
- `web/tests/console.spec.mjs`: ten workloads, payload contracts, validation
  limits, live inspector selection and selectable finished history.
- `web/tests/run-selection.spec.mjs`: a withheld older run response cannot
  replace a newer manually selected run; observed failing before the
  `runTarget` guard and passing after.
- `web/tests/landing.spec.mjs`: landing walkthrough regression passes.
- All five browser/Node suites pass against both the Vite dev server and the
  production build served by FastAPI on `:8000`.
- Python: 279 passed, 1 skipped (rootful-Docker unsupported case).
- Rust: 83 passed across the workspace suites.

## Populated capture review

Captured from the running app with real stored runs (`run-e93f83a298e3`
completed with 66 events, `run-ae4858830352` injection failed with 15 action
records), a representative approval-state fixture and a representative
confinement-denial fixture. Captures were reviewed at 1870, 1440, 935 and 390px,
including Task setup, Run evidence, Enforcement, Raw audit events and pending
approval.

Visual issues corrected after inspecting populated output:

1. The planner proposal rendered as a raw JSON block with digest noise. It now
   shows the reason and a readable field list, with the verbatim JSON behind a
   disclosure that retains every original key.
2. An empty proposal reason rendered an empty description paragraph. Empty
   reasons are now omitted.
3. Narrow-width heading alignment, duplicated view/section labels and footer
   type were tightened.

No synthetic run data ships in the application; approval and denial captures
used review-only route mocks.

## Fresh review

A fresh reviewer inspected the diff, tests and populated captures and returned
**ship after fixes**. Material findings were reproduced in tests first or fixed
with the matching assertions, then re-verified:

1. **Dropped unmatched events (fixed, RED→GREEN).** No-ID approval request/
   denial, cancellation, rejection and unknown events were invisible in the
   grouped list. They now appear as visible records with clear titles/states;
   routine lifecycle telemetry remains in the raw audit view.
2. **Hidden enforcement evidence (fixed).** Confinement denials now have an
   Enforcement section showing event, layer, reason, resource and message;
   confinement setup failure has its own state; worker empty-state wording
   defers to the denial; syscall denials are handled alongside filesystem
   denials.
3. **Narrow scroll under sticky header (fixed).** Selection now measures the
   rendered topbar before scrolling and moves focus to the pane; a 390px test
   asserts the pane clears the header.
4. **Ambiguous pending-proposal binding (fixed, RED→GREEN).** A pending
   proposal now binds to a decision only when action type and any present
   resource agree; otherwise the decision stays unbound.

Also addressed from nice-to-have feedback: readability scan now covers setup,
raw-audit, approval and footer; polling test injects a new record to verify
manual selection survives while the list grows; panel section headings are
22px; the finish proposal is labelled as a proposal; approval-pending marker on
the Run evidence tab; dateTime attributes; decorative list numbers are hidden
from assistive technology.

## Design references

- Contract: `docs/superpowers/specs/2026-12-16-focused-inspector-design.md`
- Plan: `docs/superpowers/plans/2026-12-16-focused-inspector.md`
- Approved prototype: `.impeccable/prototypes/execution-layouts/inspector.html`
- Updated tokens/drift record: `DESIGN.md`, `.impeccable/design.json`
