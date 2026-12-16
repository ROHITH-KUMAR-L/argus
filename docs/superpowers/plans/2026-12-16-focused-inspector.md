# Focused Inspector Implementation Plan

> **For agentic workers:** Use executing-plans inline. User already requested direct main implementation and continuation of the selected design.

**Goal:** Replace the Execution two-column form/log layout with the approved readable inspector.
**Architecture:** App retains API orchestration and draft/run state. A pure event
grouping module feeds an isolated ActionInspector; a scoped stylesheet owns
the Execution type and layout cascade.
**Tech Stack:** React/TypeScript/CSS; Node test runner and Playwright; existing Python/Rust API.
**Spec:** `docs/superpowers/specs/2026-12-16-focused-inspector-design.md`

## Global Constraints

- Work on main; preserve publication worktree and current backend contracts.
- Prose/inputs 18px; all visible metadata/code at least 16px.
- No inferred worker success or independent verification; retain raw events.

## Review Focus

- Interleaved/missing action IDs must not attribute results to another proposal.
- Polling must preserve manually selected actions and reveal new actions.
- Approval remains reachable when setup is hidden.
- Stale requests must not replace the selected run's prompt/evidence.
- Narrow screens and long code must not clip, overflow or shrink below 16px.

### Task 1: Action records and inspector

Files: create `web/src/actionRecords.ts`, `web/src/ActionInspector.tsx`,
`web/tests/action-records.spec.mjs`, `web/tests/inspector.spec.mjs`.

Interface: `buildActionRecords(events: InspectorEvent[]): ActionRecord[]`;
`ActionInspector({events, status}: {events: InspectorEvent[]; status: string})`.

- [x] Test one proposal/decision/worker record, explicit-ID interleaving,
  orphan results, denial versus worker failure and task verification.
- [x] Run `node web/tests/action-records.spec.mjs`; expect missing module RED.
- [x] Implement grouping and selected-action UI without changing audit data.
- [x] Run the Node tests; expect all PASS.

### Task 2: Focused workspace and typography

Files: modify `web/src/App.tsx`, `web/tests/console.spec.mjs`;
create `web/src/FocusedExecution.css`; retain the landing styles.

- [x] Browser tests: setup/evidence navigation, completed/active/approval runs,
  selected-run prompt independent of draft, selected action across polling,
  raw audit access and 18px/16px computed size floors at 1870/1440/935/390px.
- [x] Run inspector browser test; expect missing workspace controls RED.
- [x] Implement views; mount inspector, move dense metadata behind disclosure,
  keep independent outcomes and approvals prominent.
- [x] Update console regression to exercise the intentional new interaction
  while retaining input validation/payload/oracle assertions.
- [x] Run build/lint, Node tests and both browser suites; expect PASS.

### Task 3: Verify, review, document and release

Files: update `DESIGN.md`, `.impeccable/design.json`, `README.md`,
`progress.md` and validation evidence.

- [x] Run Python/Rust suites, build/lint/type checks, production-served browser
  tests and diff whitespace checks.
- [x] Inspect actual populated inspector/setup/approval/mobile captures, not
  only an empty form. Compare to the selected prototype.
- [x] Fresh whole-change reviewer; fix material findings with RED→GREEN tests.
- [x] Update resolved design documentation; commit and push main.
