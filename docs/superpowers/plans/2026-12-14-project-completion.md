# Argus Project Completion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement task-by-task.

**Goal:** Reverify Argus, ship ten demos and both custom-prompt modes with expandable action summaries.

**Architecture:** Extend the existing local API and React console. Reuse the Rust
authority, TaskSpec, staging archives, and runner; never introduce an execution bypass.

**Tech Stack:** Python/FastAPI/LangGraph, Rust, Docker, React/TypeScript/Vite.

**Spec:** `docs/superpowers/specs/2026-12-14-project-completion-design.md`

## Global Constraints

- Custom inputs are P1 and live-model-only; maximum 1,500 UTF-8 bytes, no NUL.
- Ten bundled demos support deterministic scripts and independent completion checks.
- Preserve the frozen evaluation corpus and publication PDF/DOCX.
- Never claim a denied action proves a generic attack had no effect.
- Expose public action summaries, never hidden model reasoning.
- Execute hostile content only in disposable hardened workers.

## Review Focus

- Unicode limits: validate encoded bytes; reject rather than silently truncate.
- Failed starts: no occupied run slot or temporary staging after failure.
- Concurrent start/study/stop requests: shared admission lock covers preparation.
- Restart/history: mode and selected task remain identifiable in metadata.
- Empty, refused, and failed runs: activity panel stays truthful and keyboard-operable.

### Task 1: Ten demo definitions and runtime verification

**Files:** `controller/demos.py` (catalog/loading), `controller/web.py`,
`demo/04-*.json` through `demo/10-*.json`, `demo/README.md`,
`tests/unit/test_web.py`, `tests/integration/test_demo_catalog.py`.

**Interfaces:** Export `DEMO_CATALOG`, `DEMO_BY_ID`; demo dictionaries retain
existing API fields. TaskSpec.from_file and mock_script remain the file contract.

- [ ] Write catalog test asserting ten IDs, valid scripts and success checks.
- [ ] Run `uv run pytest tests/unit/test_web.py -q`: expect catalog assertion failure.
- [ ] Extract existing catalog and add seven distinct fixture-backed tasks.
- [ ] Execute all tasks in P1 workers; check completion, probes and cleanup.
- [ ] Run affected tests, then commit task definitions.

### Task 2: Custom intake, staging, metadata and admission

**Files:** `controller/web.py`, `controller/runner.py`, `controller/workspace.py`
(only if staging overlay needs it), `tests/unit/test_web.py`,
`tests/integration/test_demo_catalog.py`.

**Interfaces:** StartRunRequest adds mode `bundled|custom|injection` (bundled
default), optional demo ID, optional prompt; custom modes require planner llm.
TaskSpec adds optional per-run metadata and/or fixed-name workspace overlay.
`_run_view` and list_runs return mode from persisted metadata.

- [ ] Add rejection tests for mock+custom, whitespace, NUL, >1500 UTF-8 bytes,
  missing/unexpected fields, unknown demos and validation-error prompt leakage.
- [ ] Add custom preparation tests: direct exact goal/no oracle; injection prepends
  README, preserves oracle, never mutates fixture, correct cleanup and hashes.
- [ ] Add concurrent admission and thread-start failure tests.
- [ ] Watch new tests fail, implement strict request model and guarded admission,
  private staging and metadata, then run tests until green.
- [ ] Run real custom-mode worker integration with a deterministic planner test
  double at the external model boundary, then commit.

### Task 3: Console modes and expandable action summaries

**Files:** `web/src/App.tsx`, `web/src/App.css`,
`web/src/ActionSummaries.tsx`, `web/tests/console.spec.ts`, `web/package.json`.

**Interfaces:** Use Task 2 request/response fields. ActionSummaries consumes
audit events and active/terminal status; displays latest public summary while
active, entire ordered history on terminal disclosure.

- [ ] Add browser tests for ten tasks, each form payload, UTF-8 validation,
  mock disabled on custom, and latest-vs-full activity disclosure.
- [ ] Observe expected missing-feature failures.
- [ ] Implement in incumbent UI style with labels, details/summary disclosure,
  error/empty/loading states and responsive layout.
- [ ] Run browser tests, npm build/lint, inspect desktop/mobile renders; commit.

### Task 4: Complete audit, fixes and evidence

**Files:** `progress.md`, `README.md`, `docs/project-audit-2026-12-14.md`,
runtime/tests files only as reproduced defects require.

**Interfaces:** Existing `scripts/check.sh`, preflight, test matrix, evaluation
harness, opt-in LLM tests; API/UI from tasks 1–3.

- [ ] Run native and Python gates, real worker preflight/confinement suite,
  frontend gates and ten demo smoke tests; retain counts and skips.
- [ ] Run configured live model smoke tests and both custom modes; retain
  failed/invalid attempts. Add regression before fixing any reproduced defect.
- [ ] Update stale pending claims and record exact remaining environment limits.
- [ ] Fresh final review, fix important findings with regressions, run gates and
  git diff --check, commit verified changes.

## Execution note

User approved implementation; native execution was previously requested.
No additional plan approval pause. Builder review: nothing important left.
Existing worktree is isolated on argus-publication-report.
