# Pinned Walkthrough Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use executing-plans for native implementation, task by task.

**Goal:** Ship the selected pinned-card landing page and matching working console.

**Architecture:** Retain the trusted API and existing run orchestration. Separate
the landing, console and navigation components; share visual tokens and types.

**Tech Stack:** React, TypeScript, CSS, FastAPI; existing Rust/Docker enforcement.

**Spec:** `docs/superpowers/specs/2026-12-16-pinned-walkthrough-design.md`

## Global Constraints

- White, graphite, muted slate-blue; self-hosted Geist; no green or hardware model.
- Preserve all actual runtime enforcement, approvals and evidence.
- Distinguish illustrative landing content from real execution results.
- Preserve the existing 1,500 UTF-8 byte custom-input cap.
- Production routes: `/`, `/execution`, `/baseline`.

## Review Focus

- Direct route loading from the production API, not just Vite.
- Switching pages during an active run must preserve state.
- Prompt disclosure must describe the selected run, not the current form draft.
- Narrow/short viewports and reduced motion must keep every step readable.
- Recorded baseline and model-independent demonstration data must remain distinct.

### Task 1: Navigation and pinned landing

**Files:** `web/src/App.tsx`, `web/src/LandingPage.tsx`,
`web/src/PipelineWalkthrough.tsx`, `web/src/index.css`, `web/src/App.css`,
`web/public/fonts/`, `web/tests/console.spec.mjs`.

**Interfaces:** `LandingPage({onExecute: () => void, onBaseline: () => void})`;
shared app route type `home | execution | baseline`.

- [ ] Add browser assertions for default landing, all six walkthrough stages,
  stage keyboard navigation, reduced motion, and navigation to `/execution`.
- [ ] Run and observe missing-route/component failures.
- [ ] Implement the approved composition and type/palette system; remove old
  green/cream global tokens. Keep active-run state in the shared app parent.
- [ ] Verify browser back/forward, scroll progression, no overflow and production build.
- [ ] Commit the landing/navigation unit.

### Task 2: Working console and prompt disclosure

**Files:** `web/src/App.tsx`, `web/src/ExecutionPage.tsx`,
`web/src/ActionSummaries.tsx`, `controller/runner.py`, `controller/web.py`,
`tests/unit/test_custom_runs.py`, `web/tests/console.spec.mjs`.

**Interfaces:** Preserve existing API request contracts. Add a redacted bounded
run-input view only if existing run metadata cannot reconstruct the actual input.
Never expose model credentials or mutate task fixtures.

- [ ] Add tests showing ten tasks, custom/injection entry, chosen task description,
  selected-run prompt after a draft changes, and old-run missing-input fallback.
- [ ] Watch failures before implementing.
- [ ] Extract/refine console layout without changing execution semantics; place
  exact task goal and user-supplied README context in a prompt disclosure.
- [ ] Verify actual custom/injection API calls, approval and failed-preflight states,
  UTF-8 limits, terminal/unverified outcomes and history selection.
- [ ] Commit the console unit.

### Task 3: Baseline, serving, and release validation

**Files:** `web/src/BaselinePage.tsx`, shared CSS, `controller/web.py`,
web/API tests, `README.md`, `DESIGN.md`, `.impeccable/design.json`.

**Interfaces:** Retain baseline API data and study-control contracts; SPA routes
must load directly without intercepting missing API or static-file errors.

- [ ] Add failing direct-route production-serving tests and baseline navigation tests.
- [ ] Implement explicit SPA route serving and matching baseline styling.
- [ ] Run frontend build/lint/browser tests, Python suite, relevant runtime tests,
  and `git diff --check`. Record exact evidence and unsupported cases.
- [ ] Capture desktop/mobile/short viewport and reduced-motion states.
- [ ] Run fresh code/visual finish review, fix material findings and document
  the built design system; commit.
- [ ] Land verified project changes onto main as requested; do not merge unrelated
  publication commits as part of this redesign.
