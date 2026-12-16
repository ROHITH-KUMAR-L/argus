# Argus

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Project evaluators and developers (confirmed 2026-12-16). Visitors need to
understand the project, inspect its mechanism and evidence, and try it.

## Product Purpose

Demonstrate task-scoped privilege confinement for code-executing agents.
An LLM proposes typed actions; Rust authorizes them; disposable Docker
workers apply Landlock and seccomp before running task code and descendants.

## Operating Context

Existing React/TypeScript/Vite frontend with a local Python/FastAPI controller.
The controller requires a supported Linux host, native Rust binaries,
a pinned hardened worker image, and passing preflight for protected runs.
Model calls happen outside workers; model credentials stay in the controller.
This is a research prototype, not a public multi-tenant execution service.

## Capabilities and Constraints

- Ten bundled tasks with live-model and deterministic mock planners.
- Direct custom prompts and suspicious README injection, live-model-only.
- Fixed server-selected policies; prompts do not grant permissions.
- Explicit human permission approval, new epochs, audit logs and run history.
- Separate baseline-study comparison for B0, B1 and P1.
- Custom free-form tasks have no independent oracle and finish unverified.
- Bundled/injection tasks retain their configured independent checks.
- Prompt intake currently caps custom text at 1,500 UTF-8 bytes.
- Public action summaries are observable activity, not hidden model reasoning.

## Brand Commitments

The name is Argus. User requests a complete replacement of the current site:
white background, no green theme, premium visual quality, a substantive
landing page and clear navigation into Execution. Selected task descriptions
and the prompt being executed must be available through a disclosure.

## Evidence on Hand

The retained deterministic comparison has 153 runs (17 scenarios, 3 arms,
3 repetitions); raw results live in evaluation/results/batch-2026-11-03/.
Attack effects: B0 24/27, B1 6/27, P1 0/27; ordinary legitimate completion:
21/21 in each arm. These are limited research observations, not proof of
general security or a live-model success rate. No customer claims,
testimonials or commercial adoption evidence are supplied.

## Product Principles

- Show the mechanism rather than claim immunity.
- Distinguish proposal, authorization, execution and independent verification.
- Make suspicious-prompt entry immediately discoverable.
- Keep prototype evidence and real execution separate from illustrations.
- Preserve enforcement and fail-closed behavior through the redesign.
