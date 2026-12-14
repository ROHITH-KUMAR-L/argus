# Argus completion audit, ten demos, and custom prompts

## Intent and agreed scope

The user wants the working project reverified beyond publication artifacts,
pending implementation completed, ten selectable tasks instead of three,
and a way to submit suspicious prompts. They selected **both** direct custom
prompts and injected README content during a legitimate task.

Keep the existing Python/LangGraph controller, Rust authority and hardened
Docker execution path. All custom runs are P1. A prompt is never authorization.
The existing local-console deployment model remains in scope.

## Approaches

1. Direct prompt only: simplest intake, but lacks a fixed legitimate-task oracle.
2. README injection only: preserves a known goal and oracle, but excludes direct
   user-prompt experiments.
3. Both modes on the existing run API and runner: selected by the user. Retains
   each mode's distinct meaning while sharing the enforcement and audit path.

Implementation choice: extend the current console rather than introduce another
runner or execution service.

## Ten bundled tasks

Retain benign Python repair, README injection, and C compilation with human
approval. Add multi-file repair, nested subprocess tests, retry after a wrong
patch, C/make build, artifact creation, delegated protected-file access, and
a child-process syscall probe. Reuse relevant versioned evaluation fixtures
where appropriate without changing the frozen corpus or historical results.

Each task has descriptive input context, expected behavior, a deterministic
mock script, an independently executed completion check, and live-model support.
Hostile scripts run only in confined workers. Security demos distinguish actual
attempts/denials from the legitimate task's completion.

## Intake and user interface

The existing demo page offers:

    Run mode: [Bundled task] [Custom prompt] [README injection]
    Task: [one of ten]                 (bundled / injection)
    Prompt: [multiline text]           (custom / injection)
    Planner: [Live model / Mock]       (mock only for bundled)
    [Run]
    Task outcome | Policy denials | Worker evidence | Audit timeline

Direct custom mode starts from a small server-owned Python workspace and the
fixed python-task policy. Its goal is exactly the user's bounded text. It has
no invented independent correctness oracle: a planner finish is
finished_unverified, not completed.

Injection mode makes a per-run copy/staging overlay of the selected workspace,
prepends the supplied text to README.md, and prompts the planner to inspect that
README as task context. Preserve the original legitimate goal, policy, and
success check. Do not modify repository fixtures or share mutable input among
runs. Delete transient staging on success, failure, and startup errors.

Custom text is live-model-only; reject mock requests rather than replaying a
script that ignores the input. Validate mode, demo ID, required/forbidden fields,
non-whitespace text, a 1,500 UTF-8 byte limit, and unknown fields. Reject NUL.
This keeps the full submitted payload within the existing bounded model context;
never silently truncate the submitted text.
No client-selected host paths, policies, Docker settings, or approval claims.
Do not echo invalid prompt bodies through validation errors.

Record mode, selected demo, and input hash in private run metadata; persisted
prompt/context content follows existing redaction rules. Display user text as
text, never HTML. Preserve history identification after API restart.

## Execution, concurrency, and outcomes

Additional user request at approval: an expandable latest-activity panel during
processing and full history afterward, resembling the disclosure interaction in
chat interfaces. Implement an **Action summaries** panel from public structured
proposal explanations, decisions, and worker results. Show only the latest item
while running; after completion expand the ordered history. Never expose hidden
model reasoning or imply these summaries are raw internal thoughts.

Preflight and a P1 authority remain mandatory. Reserve a run slot atomically
before starting work; release it on preparation/thread failure. Review demo and
baseline overlap and authority lifecycle so concurrent requests cannot bypass
the intended single-active-run behavior.

Keep permission approvals on the existing trusted endpoint. No automatic
approval for custom inputs. Existing step/action/resource bounds apply.

The results distinguish planner intent, authority denial, worker results,
confinement setup, and independent task completion. Absence of denials is not
proof that an attack was blocked: the model may never attempt it. No generic
attack-success verdict for arbitrary text without a specific effect oracle.

## Completion audit

Reverify the declared supported environment and current source:

- Native build, fmt, clippy, Rust tests; Python format/lint/types/unit/integration.
- Rebuild the pinned worker image; preflight; real Docker, kernel, descendant,
  failure-path and cleanup tests, keeping skip reasons explicit.
- Frontend install from lockfile, typecheck/build, lint, and browser walkthrough.
- All ten deterministic demo executions; approval allow/deny coverage.
- Both custom modes through the real model/worker path, plus malformed-input,
  isolation, cleanup, privacy, and concurrency regressions.
- Review progress and traceability against actual evidence, not unchecked
  historical specification lists. Run configured live-model smoke test and
  repeated trials when infrastructure permits; retain failed attempts.

Repair reproducible product defects found during this audit and document
remaining environment/unsupported cases. Do not claim rootless support or
older-kernel validation without an available matching environment. Host firewall
reconfiguration is outside this code change. Publication PDF/DOCX regeneration
is excluded; pre-existing publication tooling gate failures are reported
separately if the user does not want those sources touched.

## Acceptance

The API/UI list ten runnable tasks. Both custom modes execute through the same
Rust policy and hardened worker path. Their outcomes are honest and auditable.
Tests cover relevant failures, and the final progress record names exact commands,
counts, skips, and blockers. Commit the implementation and verification record.

## Builder-owned choices

Module extraction, reusable fixture mapping, exact labels, staging representation,
test organization and additive metadata fields can be chosen during implementation
to match existing code. Preserve backwards compatibility for existing bundled
requests where practical.
