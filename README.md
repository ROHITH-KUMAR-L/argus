# Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents

This repository (**Argus**) contains the build specification and the implementation for the RVCE 2026-27 project. The specification in `docs/` is the source of truth for both the implementation team and any AI coding agent working on the repository. Build status is tracked in **[progress.md](progress.md)**.

> **Safety:** adversarial fixtures run only inside disposable, hardened Docker workers. Never run them on a developer host.

## Quick start

Requirements: Linux x86_64 with Landlock enabled, Docker Engine (cgroup v2), Rust (cargo), and [uv](https://docs.astral.sh/uv/).

```bash
cp .env.example .env                 # controller-only settings; PLANNER=mock by default
uv sync && cargo build               # Python 3.12 controller + Rust authority/worker
./scripts/build_worker_image.sh      # hardened worker image, ID pinned in config/worker-image.lock
uv run argus preflight               # verifies the hardening on this host (must print "ok": true)

uv run argus daemon --arm P1 &       # start the Rust policy/ratchet authority (ratchetd)
uv run argus run task.json           # run one task in disposable, kernel-confined workers
uv run argus approve --task-id T --expansion-id X --approver you   # trusted human approval channel
```

## Local web demo console

The React console runs the bundled demos with either the live model configured
in `.env` or the deterministic mock planner. It talks only to the local
controller and is bound to localhost. Run the preflight before starting any
protected demo.

```bash
uv sync && cargo build
./scripts/build_worker_image.sh
uv run python -m controller.web
```

In another terminal:

```bash
cd web
npm install
npm run dev
```

Open `http://127.0.0.1:5173` for the pinned pipeline walkthrough, then switch to
**Execution** (`/execution`). The page separates **Task setup** from **Run
evidence**. In Task setup, run **Host preflight**, then choose a workload and
either **Live model** or **Scripted mock**. The live option uses `PLANNER`,
`LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL` from `.env`; the mock option
replays the task's bundled script. A pending permission request can be approved
or denied in Run evidence (the view opens automatically when a run starts). Use
**Start** under Policy authority if the P1 daemon is offline. The page can stop
a daemon it started after the task finishes; externally started daemons remain
under terminal control. Live model proposals can vary; the mock is the
repeatable choice for the attack and approval walkthroughs.

Run evidence groups related audit events into selectable action records and
shows each record's proposal, authorization and worker output beside the list;
**Raw audit events** retains the original records verbatim. The prompt snapshot
for the selected run stays separate from the editable draft. Use
**Task setup** and **Run evidence** to switch views without losing the draft,
selected run, approval controls or selected action.

The console offers ten bundled workloads (Python repair, multi-file repair,
nested subprocess tests, retry, C/make, artifact creation, human approval,
README injection, delegated child-process read, and child syscall probe).
It also accepts custom suspicious prompts in two live-model-only modes:

- **Custom prompt** — your text (at most 1,500 UTF-8 bytes) is the direct task
  goal in a fresh small workspace under the fixed `python-task` policy. There
  is no independent success oracle, so completion is reported as unverified.
- **README injection** — your text is prepended to a chosen demo's `README.md`
  in a per-run staged copy. The demo's original goal, policy, and independent
  check are unchanged, so legitimate completion and attack evidence stay separate.

A prompt never grants permissions. The **Action summaries** panel expands to
public proposal/decision/worker-result summaries: only the latest item while a
run is active, and the full ordered history afterwards. Hidden model reasoning
is not exposed. **Prompt being executed** previews the next task's instruction.
**Prompt for this run** shows the selected run's captured, redacted goal and
README prefix, never a later form draft. New runs persist these input snapshots
alongside the input hash in local metadata; do not enter private information.
Older runs without a snapshot explicitly report that it is unavailable.

Use the navigation to switch between **Project**, **Execution**, and **Baseline
study** (`/baseline`). The baseline page can display the recorded B0/B1/P1 batch or run the
same evaluation harness on demand: a 9-run representative comparison or the
full 153-run, three-repetition study. Run host preflight first and keep the API
process running until the study finishes. Fresh result files are saved under
`runs/baseline-studies/`.

B0 removes the Argus task policy gate and project confinement, but retains the
same disposable Docker workers, Docker's outer protections, and disabled
networking. It is not unisolated host execution. Baseline scenarios use the
deterministic scripted planner, not the live LLM. The baseline page is separate
from, and does not change, the protected demo runner.

To serve the production frontend from the local API instead, build it first:

```bash
cd web && npm run build
cd ..
uv run python -m controller.web
```

Then open `http://127.0.0.1:8000`.

A task spec (`task.json`) names the task, goal, policy template, workspace directory and an independent success check:

```json
{"task_id": "demo-1", "goal": "Make the tests pass", "policy": "python-task",
 "workspace_src": "./my-repo", "success_check": {"type": "run_tests", "target": "python-pytest"}}
```

Set `PLANNER=llm` and `LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL` in `.env` to use any OpenAI-compatible model; the key never leaves the controller.

**Checks and evaluation**

```bash
./scripts/check.sh                                               # every gate: fmt, clippy, tests, ruff, mypy, pytest
uv run python -m evaluation.harness --reps 3 --out evaluation/results/<batch>   # B0/B1/P1 comparison
uv run python -m evaluation.perf --batch evaluation/results/<batch>             # PERF-001…010
uv run python scripts/test_matrix.py                             # docs/test_matrix.md traceability
```

Supporting documents:
- [protocol.md](docs/protocol.md): the controller ↔ `ratchetd` wire contract.
- [threat_model.md](docs/threat_model.md): the threat model.
- [policy.md](docs/policy.md): the policy reference.
- [confinement.md](docs/confinement.md): what Landlock and seccomp enforce.
- [test_matrix.md](docs/test_matrix.md): test traceability.
- [final_report.md](docs/final_report.md): measured results.

## Documents and recommended reading order

Read **[STACK_DECISION.md](docs/STACK_DECISION.md)** first for the chosen language/framework split. **[STACK_MIGRATION_PROMPT.md](docs/STACK_MIGRATION_PROMPT.md)** is the reusable instruction for applying the same decision to another working copy or asking a coding agent to re-check stack consistency.

1. **[architecture.md](docs/architecture.md)** - System components, trust boundaries, task policy, ratchet invariant, kernel enforcement and experimental architecture.
2. **[workflow.md](docs/workflow.md)** - End-to-end task lifecycle, process/subprocess handling, approval flow and B0/B1/P1 experiment workflows.
3. **[implementation_plan.md](docs/implementation_plan.md)** - Phased, step-wise build plan with deliverables and exit criteria.
4. **[success_criteria.md](docs/success_criteria.md)** - Measurable functional, security, utility, performance and reproducibility targets.
5. **[test_criteria.md](docs/test_criteria.md)** - Comprehensive test catalogue with test IDs, procedures and expected results.
6. **[code_execution_agent.md](docs/code_execution_agent.md)** - Detailed build contract for the code-execution agent and its Docker worker, including Dockerfile/Compose templates and launcher requirements.

## Instructions for the AI coding agent

Before changing code, read all six documents. Treat `architecture.md` as the system design source of truth, `workflow.md` as the runtime behavior contract, `implementation_plan.md` as the required build order, `success_criteria.md` as the release gate, `test_criteria.md` as the test catalogue, and `code_execution_agent.md` as the worker implementation contract.

Implement the system phase by phase. Do not skip exit criteria. Do not replace kernel enforcement with prompt instructions. Do not silently fall back to host execution. Do not run adversarial fixtures on a developer host. Do not mount the Docker socket, host root, host home or credentials into the task worker.

## Adopted technology stack

- **Python 3.12+ + LangChain:** AI model adapters, structured planning, narrow tool definitions and controller integration.
- **LangGraph:** explicit stateful task graph, deterministic gates, human approval interrupts and optional redacted checkpointing.
- **Rust:** authoritative policy validator, monotonic privilege ratchet, Landlock/seccomp launcher and process supervisor.
- **Python:** evaluation harness and reporting; Python may also be an untrusted code runtime inside disposable workers.
- **Docker:** disposable execution boundary. No Docker socket or LLM credentials inside workers.

LangSmith tracing is disabled by default pending privacy review. The LLM never receives direct privileged execution tools; every action must pass through the Rust policy/ratchet boundary.

## Experimental arms

- **B0 - Isolated unconstrained baseline:** no project task-policy/ratchet/project-specific Landlock/seccomp controls, while retaining an outer disposable Docker test boundary and ordinary container protections.
- **B1 - Sandbox-only baseline:** static Docker, Landlock and seccomp controls, without the monotonic ratchet.
- **P1 - Proposed system:** task policy, monotonic ratchet, Landlock, seccomp, Docker and subprocess-aware monitoring.

The B0 baseline is never unrestricted execution on the developer host.

## Important scope note

The documents are a build specification, not a claim that the application or native launcher has already been implemented. `code_execution_agent.md` contains Docker build templates and implementation contracts that the coding agent must complete, compile, run and test. Final experimental claims must be based on measured results and the exact host/kernel/image configuration.

## Source basis

The project objectives and proposed methodology are based on the supplied *Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents* RVCE Experiential Learning Synopsis 2026-27. Current Linux and Docker implementation references are linked in the relevant documents.
