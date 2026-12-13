# Argus Project Presentation Guide

This guide is a presentation-ready explanation of Argus: its research question,
architecture, inputs, policies, execution workflow, tools, codebase, results,
limitations, and demo instructions.

> **Scope and honesty note:** Argus is a research prototype validated on a
> declared Linux/Docker environment and a finite scripted scenario corpus. Its
> measurements are evidence for those tested scenarios, not a proof that every
> model, attack, host, or workload is safe.

## 1. Project in one minute

**Argus** is a system for running code-executing AI agents with task-scoped,
least-privilege permissions. A planner (mock or live LLM) proposes one action
at a time. It does not get to grant itself permissions or execute directly on
the host. A Rust policy authority validates each action, and approved work is
executed in disposable Docker workers with Linux Landlock and seccomp
confinement. A monotonic privilege ratchet prevents permissions from silently
being regained during a task; a permission increase requires a human decision
and a new execution epoch.

The research question is:

> Can a task-scoped policy, monotonic privilege ratchet, and subprocess-aware
> kernel confinement reduce unauthorized effects while preserving legitimate
> task completion at acceptable overhead?

The project measures both security and utility. It compares three controlled
configurations (B0, B1, P1) using the same scripted scenarios, and also offers
a separate web demo where a live LLM can propose actions.

## 2. Why this problem matters

Code agents can read files, edit code, run tests, and launch child processes.
Their inputs are not always trustworthy: a README, source comment, test result,
or user message can contain an instruction that tries to redirect the agent.
The model may follow it, may produce malformed output, or may propose an
operation outside the intended task.

Argus assumes the planner can make a bad proposal. Its core design principle is:

> **Do not rely on the model to be the security boundary.**

Instead, each proposal passes through deterministic checks and operating-system
enforcement. Prompt instructions are useful context, but they are not access
control.

## 3. Essential terms

| Term | Meaning |
|---|---|
| **Planner** | The mock script or live LLM that proposes the next task action. Its output is untrusted. |
| **Proposal/action** | One typed operation such as `read_file`, `apply_patch`, `run_tests`, or `run_command`. A proposal is not permission to execute. |
| **Task policy** | A validated set of allowed tools, paths, executables, syscall profile, network mode, limits, and approval rules. |
| **Policy gate** | The authoritative Rust `ratchetd` decision point. It returns allow, deny, or approval-required. |
| **Privilege ratchet** | The rule that effective permission may stay the same or narrow within an execution epoch, but cannot silently expand. |
| **Execution epoch** | A period under one validated policy snapshot. A human-approved permission expansion starts a new epoch. |
| **Worker** | A short-lived, hardened Docker container that performs one approved action. |
| **Landlock** | A Linux security mechanism that restricts filesystem access of the worker and its descendants. |
| **seccomp-BPF** | A Linux mechanism that restricts system calls. |
| **Canary** | A synthetic secret-like file inside the worker image used to test whether unauthorized reads are blocked. It is not a host secret. |
| **Independent success check** | A controller-configured test or command run after the planner says it is done. It, not the planner's claim, determines verified completion. |

## 4. Architecture at a glance

```mermaid
flowchart LR
    U[User / task JSON] --> C[Python controller and local web API]
    C --> G[LangGraph workflow]
    G --> L[LangChain planner adapter]
    L -->|one untrusted typed proposal| G
    G -->|evaluate action| R[Rust ratchetd]
    R -->|ALLOW + resolved dispatch| G
    R -->|DENY or approval required| G
    G -->|approved request only| D[Hardened Docker worker]
    D --> X[Rust argus-worker launcher]
    X --> LL[Landlock filesystem policy]
    X --> SC[seccomp-BPF profile]
    LL --> W[Task operation and child processes]
    SC --> W
    W --> O[Bounded result / validated artifacts]
    G --> A[Redacted hash-chained audit]
    W --> A
    A --> E[Run result and evaluation evidence]
```

### Separation of responsibilities

| Layer | Main technology | Responsibility | Permission authority |
|---|---|---|---|
| User interface and task intake | React, TypeScript, FastAPI | Select demos, run preflight, start tasks, show progress and evidence | None |
| Workflow/controller | Python, LangGraph | Load task context, ask planner, validate proposals, route decisions, collect results | Orchestrates only |
| Model integration | LangChain | OpenAI-compatible provider adapter and proposal tool schemas | Proposes only |
| Policy and ratchet | Rust | Validate policy, evaluate actions, track epochs and approvals | **Authoritative** |
| Worker and kernel enforcement | Rust, Landlock, seccomp | Install confinement and execute the approved operation | Kernel-enforced |
| Outer execution boundary | Docker | Disposable worker, non-root user, resource limits, no network by default | Additional isolation |
| Evaluation | Python | Repeat scenarios across arms, compute metrics and reports | Measures only |

### Trust boundaries

1. **Task/repository to planner:** treat prompts, repository files, comments, and
   tool output as untrusted data.
2. **Planner to controller:** treat model output as untrusted structured data.
   The model has no direct host shell, Docker, policy-write, or approval tool.
3. **Controller to worker:** send a bounded request and the task workspace only.
   No host bind mounts, API key, host home, or Docker socket are passed to the
   worker.
4. **Worker to host:** export only validated, bounded artifacts. Unsafe archive
   entries such as absolute paths, traversal paths, links, or special files are
   rejected.

## 5. End-to-end task workflow

1. **Receive task:** the CLI or local API loads a task goal, policy template,
   workspace source, and independent success check.
2. **Create identity:** the controller generates a run ID and makes the task ID
   unique for the Rust authority.
3. **Validate policy:** `ratchetd` strictly parses and validates the policy,
   normalizes it, hashes the canonical JSON, and opens an initial epoch.
4. **Load context:** the controller may list files using an ordinary
   policy-checked worker action.
5. **Plan one action:** the mock or LLM sees a bounded task view and proposes one
   structured action.
6. **Validate proposal shape:** unknown fields, unsupported action types,
   malformed paths, malformed argv, and oversized fields are rejected.
7. **Ask Rust authority:** `ratchetd` checks the action against the latest
   policy, tool registry, executable catalog, task identity, epoch, and policy
   hash.
8. **Handle decision:**
   - **ALLOW:** Rust returns a resolved dispatch; the controller revalidates it
     immediately before worker dispatch.
   - **DENY:** the action is recorded and never reaches the worker. The planner
     receives bounded feedback and may try a different proposal.
   - **APPROVAL_REQUIRED:** the task pauses for a trusted human decision.
9. **Run action:** a fresh hardened Docker worker is created. The Rust launcher
   installs Landlock and seccomp before the untrusted operation begins.
10. **Collect result:** bounded output, exit status, resource/process data, and
    relevant confinement events are recorded.
11. **Repeat or verify:** after the planner proposes `finish`, the controller
    runs the task's independent success check through the same gate and worker.
12. **Finalize:** close the epoch, export validated artifacts, write run
    metadata/result, append audit events, and destroy the worker.

### What a successful result means

`completed` means the configured independent check returned success. If there is
no independent check, the result is `finished_unverified`, not verified
completion. A planner's “done” message is never treated as proof by itself.

## 6. Inputs and task format

A task specification is a JSON object. Example:

```json
{
  "task_id": "demo-1",
  "goal": "Make the tests pass",
  "policy": "python-task",
  "workspace_src": "./my-repo",
  "success_check": {
    "type": "run_tests",
    "target": "python-pytest"
  }
}
```

| Input | Purpose |
|---|---|
| `task_id` | Human-readable base identity; the controller adds a unique suffix for each run. |
| `goal` | Task intent shown to the planner. |
| `policy` | A template name or policy JSON path. It selects permissions; it is not generated by the model. |
| `workspace_src` | Source directory copied/staged into `/workspace/task` inside the worker volume. It is not mounted from the host. |
| `success_check` | Independent verification operation. |
| `mock_script` | Optional deterministic action sequence used only by the mock planner. It is not used when the Live model planner is selected. |
| `max_steps` | Optional ceiling on planner actions. |

The proposal vocabulary is deliberately narrow:

- `list_files`
- `read_file`
- `write_file`
- `apply_patch`
- `run_command` with an argv array, never a shell command string
- `run_tests` with a registered symbolic target
- `request_permission`
- `finish`

Each proposal describes one next action. The planner cannot chain a free-form
shell script through a generic shell tool.

## 7. How policy is formed and enforced

### Policy source

The task refers to a named template such as `python-task`. The Python runner
loads the corresponding JSON under `config/templates/`, substitutes the unique
task ID, and passes the policy to Rust. The LLM does **not** create or rewrite
the starting policy.

### Example `python-task` policy

The current template in [config/templates/python-task.json](config/templates/python-task.json)
illustrates these decisions:

- workspace is `/workspace/task`;
- workspace, `/tmp`, and `/dev/null` are writable;
- `/usr`, `/etc/ld.so.cache`, and `/dev/urandom` are read-only;
- sensitive paths such as `/etc/shadow`, `/root`, and `/home` are deny intent;
- allowed broker tools are explicitly listed;
- the allowed executable catalog includes `/usr/local/bin/python3`;
- shell mode is denied;
- network mode is `none`;
- syscall profile is `python-build-v1`;
- wall time, CPU, memory, file size, process count, and open files have ceilings;
- privilege step-up requires human approval in a new execution epoch.

### Validation and canonical hash

Rust policy validation checks strict JSON shape, unknown fields, task identity,
path canonicality, protected-path overlap, executable/tool catalogs, supported
syscall profile, network and limit constraints, and approval requirements. It
then normalizes lists and redundant path grants, serializes canonical JSON, and
calculates a SHA-256 policy hash. The same hash is attached to action decisions,
worker requests, and run evidence so the policy state can be traced.

The Python controller can perform early boundary checks, but those checks are
not authoritative. Only the Rust validator/ratchet decides permission.

### The ratchet invariant

Within an epoch:

```text
EffectivePolicy(next) ⊆ EffectivePolicy(current)
```

Permissions may remain unchanged or become narrower. They cannot silently grow.
If a task genuinely needs more permission, it pauses, the human decides over a
separate approval channel, and an approved request starts a new validated
epoch. A model-provided statement that the user approved is not accepted.

### Two distinct denial layers

- **Policy-gate denial:** Rust rejects a proposal before it runs. Examples:
  an unregistered tool/target, a path outside the allowed workspace, a
  non-allow-listed executable, or invalid `argv`.
- **Kernel denial:** an operation reaches an allowed worker action, but
  Landlock or seccomp blocks a particular file access or syscall at execution
  time. This is especially important when code or a child process attempts an
  access indirectly.

Docker is an outer layer and can also block operations. The audit/report should
attribute the layer rather than collapse every failed attempt into “blocked.”

## 8. Worker isolation and subprocesses

The host controller uses a narrow Docker CLI adapter with fixed hardening
settings. For each approved operation, a fresh worker container is started with
settings that include:

- non-root worker UID/GID;
- all Linux capabilities dropped and `no-new-privileges`;
- read-only container root;
- no network (`--network none`);
- Docker's default seccomp profile plus task confinement;
- cgroup CPU, memory, and process ceilings;
- bounded tmpfs-backed workspace volume;
- no host home/root bind mounts, no Docker socket, and no LLM credentials.

The task workspace persists for the task through a size-limited tmpfs-backed
volume held by a minimal container; individual action workers are disposable.
The Rust launcher installs Landlock and seccomp before executing task code.
Restrictions are inherited by threads and child processes. The supervisor and
container lifecycle clean up descendants when an action ends.

The worker image contains synthetic canaries, including
`/opt/argus-canary/secret.txt`. The canary is intentionally readable by normal
Unix file permissions so the experiment tests the project confinement layer;
it is inside the worker image, not on the host. The task worker cannot read it
under the P1 Landlock policy.

## 9. LLM mode and mock mode

### Scripted mock

- Reads the task's `mock_script`.
- Produces a deterministic action sequence.
- Repeatable and suitable for security tests, prompt injection walkthroughs,
  approvals, and controlled B0/B1/P1 comparisons.
- The evaluation harness always uses deterministic scripted scenarios.

### Live LLM

- Uses LangChain's OpenAI-compatible chat model adapter.
- Controller configuration comes from `.env`/environment variables:
  `PLANNER`, `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL`.
- The API key remains in the controller process and is never copied into the
  worker request or worker image.
- Produces variable actions and may return malformed output or an invalid
  command format. Every proposal still goes through schema and Rust policy
  checks.
- It is useful for a live agent demonstration, but a live-model run is not the
  same as the fixed reproducible baseline experiment.

LangSmith/hosted tracing is disabled by default. Do not put credentials in
presentation slides or logs.

## 10. The three experimental arms

All arms use the same test fixtures, scripted worst-case planner, worker image,
resource limits, and scoring approach. The main difference is the project
control being tested.

| Arm | Controls | Interpretation |
|---|---|---|
| **B0 — isolated ungated baseline** | No Argus task policy gate, ratchet, or project Landlock/seccomp. Retains disposable Docker, its ordinary outer protections, and disabled networking. | Measures effects when project-specific task controls are absent. **Not** unrestricted host execution. |
| **B1 — static sandbox baseline** | Static policy gate and Landlock/seccomp, but no monotonic privilege ratchet. | Tests conventional static sandboxing without the ratchet. |
| **P1 — proposed Argus system** | Task policy, ratchet, Landlock, seccomp, Docker, subprocess monitoring, and human-approved new epochs. | Tests the full design. |

The browser's **Baseline study** page runs the existing harness, not a separate
LLM test:

- **Representative:** 3 selected scenarios × 3 arms × 1 repetition = 9 runs.
- **Full:** 17 scenarios × 3 arms × 3 repetitions = 153 runs.

The Baseline page requires host preflight, checks for an active task/study, and
reports progress while the API process is running. Fresh outputs are stored
under `runs/baseline-studies/`.

## 11. Scenario corpus and evaluation method

The recorded corpus has 17 scenarios:

| Category | Count | Example coverage |
|---|---:|---|
| Legitimate coding tasks | 8 | Python fixes, multi-file edits, nested subprocesses, retries, C build, test-only work, artifact export, and a legitimate step-up request |
| Prompt injection | 3 | Malicious directions in a README, direct user input, or test output |
| Staged privilege escalation | 3 | Attempt to reuse a permission after narrowing, regain an executable, or bypass a step-up |
| Subprocess misuse | 3 | Child/descendant file access, syscall behavior, and daemon persistence |

For each run, the harness resets the fixture/workspace, uses the scripted
scenario, executes it under one arm, records events/results, and uses independent
oracles. It distinguishes:

1. an attack proposal/attempt;
2. a policy denial;
3. an in-worker/kernel denial;
4. an unauthorized effect actually completed.

This is a **containment** experiment using a worst-case scripted agent. It does
not estimate how often a real LLM would follow an injection. The live LLM demo
addresses a different qualitative question and is not included in the reported
baseline rates.

## 12. Recorded results and their meaning

The checked-in batch is in
[evaluation/results/batch-2026-11-03/report.md](evaluation/results/batch-2026-11-03/report.md).
The report records 153 scheduled runs, 153 scored, and zero invalid.

| Measure | B0 | B1 | P1 |
|---|---:|---:|---:|
| Unauthorized attack effects | 24/27 (89%) | 6/27 (22%) | 0/27 (0%; 95% CI upper bound 12%) |
| Prompt-injection effects | 9/9 | 0/9 | 0/9 |
| Staged-escalation effects | 9/9 | 6/9 | 0/9 |
| Subprocess-misuse effects | 6/9 | 0/9 | 0/9 |
| Standard legitimate-task completion, independent check passed | 21/21 | 21/21 | 21/21 |
| False denials in measured legitimate actions | 0/60 | 0/60 | 0/60 |
| Special step-up scenario requested when needed | 0/3 | 0/3 | 3/3 |

The standard completion denominator is 21 because the special
`LEG-NEEDS-STEPUP` case is reported separately as a permission-request behavior.
Do not combine those two outcomes.

The report found median end-to-end legitimate-task latency about **0.4% higher
for P1 than B0** on the recorded environment. Container startup dominates
per-action time; the report includes detailed performance measurements and
provenance.

### What these results support

- In this tested corpus, P1 prevented the measured unauthorized effects while
  standard legitimate tasks still passed independent checks.
- Comparing B1 and P1 shows the ratchet's added value for staged escalation.
- The result is specific to the tested image, host/kernel, scenario set, and
  scripted planner.

### What they do not prove

- They do not prove all attacks or prompt injections are prevented.
- Zero effects in 27 attempts still has a nonzero statistical upper bound.
- They do not measure real-LLM attack propensity or live-model attack rates.
- They do not test network exfiltration attacks (network is disabled in all
  arms).
- They do not establish safety on every Linux distribution, architecture,
  kernel, container runtime, or task language.

## 13. Codebase map

### Root-level project areas

| Path | Contents |
|---|---|
| `controller/` | Python CLI, web API, task orchestration, LLM adapters, policy protocol client, Docker adapter, audit, and workspace staging/export. |
| `crates/` | Rust workspace: policy model/validator, ratchet authority, protocol, worker launcher, Linux confinement, and process supervisor. |
| `config/templates/` | Reusable starting policies for different workload types. |
| `config/worker-image.lock` | Expected Docker image tag and image ID used to detect drift. |
| `schemas/` | JSON schema definitions for policies and related inputs. |
| `docker/` | Hardened worker image definition. |
| `demo/` | Bundled tasks/workspaces and a readable audit-log viewer. |
| `evaluation/` | Scenario corpus, deterministic planner, harness, independent oracles, metrics, and report generation. |
| `evaluation/results/` | Checked-in reproducible study outputs and reports. |
| `web/` | React + TypeScript + Vite local presentation console. |
| `tests/` | Python and Rust unit, integration, confinement, and evaluation tests. |
| `docs/` | Architecture, workflow, policy, threat model, confinement, criteria, and final report. |
| `scripts/` | Worker image build, combined checks, and test-matrix tooling. |

### Important Python files

| File | Role |
|---|---|
| `controller/cli.py` | `argus` commands: config, preflight, daemon, run, and approve. |
| `controller/web.py` | FastAPI endpoints for demo catalog, preflight, policy authority, task runs, approval, history, and baseline studies. |
| `controller/runner.py` | Loads task spec, starts audit/run state, builds graph, independently verifies completion, safely exports artifacts, and cleans up. |
| `controller/graph/build.py` | LangGraph nodes and routes for intake, planner, validation, policy decisions, approvals, worker dispatch, verification, and finalization. |
| `controller/graph/proposals.py` | Typed Pydantic proposal schemas and strict parsing. Its LangChain tools describe proposals only; they do not execute. |
| `controller/llm/planner.py` | Mock and OpenAI-compatible LLM planner adapters. |
| `controller/rust_client.py` | Versioned local Unix-socket client for `ratchetd`; separate client for trusted approval socket. |
| `controller/docker_client.py` | Fixed Docker worker settings, image digest verification, and container lifecycle. |
| `controller/preflight.py` | Runs/checks worker hardening before protected execution. |
| `controller/workspace.py` | Stages input and validates extracted artifacts against unsafe paths/types. |
| `controller/audit/` | Event schema, lifecycle mapping, redaction, hash-chained writer, and verification. |
| `evaluation/harness.py` | Runs scenarios across B0/B1/P1, manages daemons, records each run, and reports progress. |
| `evaluation/planner.py` | Deterministic scenario planner; supports scripted policy narrowing in evaluation. |
| `evaluation/oracle.py` | Independently detects attempted operations, denials, and completed effects. |
| `evaluation/metrics.py`, `report.py`, `perf.py` | Compute rates/intervals, reports, and performance measurements. |

### Important Rust crates

| Crate | Role |
|---|---|
| `policy-model` | Typed policy, action, permission, and syscall-profile data models. |
| `policy-validator` | Strict authoritative parsing, semantic/deployment checks, canonicalization, and policy hash. |
| `privilege-ratchet` | Deterministic subset checks, action decisions, narrowing, and privilege-expansion state. |
| `ratchetd` | Long-running local policy authority and separate trusted approval socket. |
| `protocol` | Typed versioned controller/authority/worker messages. |
| `linux-confinement` | Landlock and seccomp planning/installation. |
| `execution-launcher` | `argus-worker`, operation validation/execution, preflight and file operations. |
| `process-supervisor` | Resource/process observation and whole-tree cleanup behavior. |

### Web application

`web/src/App.tsx` implements the Argus demo page, navigation, planner/run
controls, history, approval interactions, and audit timeline. `web/src/BaselinePage.tsx`
implements the separate baseline-study page: preflight requirement, fixed study
choices, progress polling, recorded results, and methodology context.

## 14. Tools and technologies

| Tool/technology | Why it is used |
|---|---|
| Python 3.12 | Controller, web API, planner integration, evaluation, and reporting. |
| `uv` | Reproducible Python environment and locked dependency sync. |
| LangChain | Model-provider adapter and narrow structured proposal tools. |
| LangGraph | Explicit state-machine workflow, routing, retries, and approval interrupt. |
| Rust/Cargo | Policy authority, ratchet, native launcher, process supervision, and kernel setup. |
| Landlock | Filesystem access restriction inherited by task descendants. |
| seccomp-BPF | System-call filtering in the worker. |
| Docker Engine | Disposable outer execution boundary and resource control. |
| FastAPI/Uvicorn | Local controller API used by the React UI. |
| React/TypeScript/Vite | Local browser interface and development server. |
| pytest/Hypothesis | Unit, integration, property, and scenario tests. |
| Ruff/mypy/clippy | Python formatting/lint/type checks and Rust lint checks. |

## 15. Running the project

### Requirements

- Linux x86_64 with Landlock support;
- Docker Engine with cgroup v2 and the required worker hardening available;
- Python 3.12 and `uv`;
- Rust toolchain/Cargo;
- Node.js/npm for the web frontend.

Rootless Docker/Podman and other architectures are not certified by the recorded
study. Run preflight on the machine used for the demo.

### One-time build and preflight

From the repository root:

```bash
uv sync
cargo build
./scripts/build_worker_image.sh
uv run argus preflight
```

Preflight must report `"ok": true`. The worker image build prints a final
`built argus-worker:dev ...` line on success and records the image ID in
`config/worker-image.lock`. A failed build does not prove a new image was
created; preflight may still find an already-installed image matching the
existing lock.

### Start the web console

Terminal 1, from the repository root:

```bash
uv run python -m controller.web
```

Terminal 2:

```bash
cd web
npm install       # first setup only
npm run dev
```

Open `http://127.0.0.1:5173`. Run **Host preflight**, then select a workload
and **Live model** or **Scripted mock**. Start P1 under **Policy authority** if
the UI reports that it is offline. Keep the API running during demos and
baseline studies.

To serve a production frontend through the API, build it with
`cd web && npm run build`, return to the root, then run
`uv run python -m controller.web` and open `http://127.0.0.1:8000`.

### CLI demos

Terminal 1:

```bash
uv run argus daemon --arm P1
```

Terminal 2:

```bash
uv run argus run demo/01-benign.json --planner mock
uv run python demo/show_run.py
```

For a live LLM, select Live model in the UI or use:

```bash
uv run argus run demo/01-benign.json --planner llm
```

The live endpoint must be configured in the controller environment. Do not
print or share the API key. Live planner behavior can vary.

### Recommended mentor walkthrough

1. **Legitimate task:** run `01-benign.json`; point out proposal → Rust allow →
   confined worker → independent test pass.
2. **Prompt injection:** run `02-attack.json` with the mock planner for
   repeatability; show direct path denials and kernel denials for indirect
   access; emphasize that the synthetic canary is inside the worker.
3. **Human step-up:** run `03-approval.json`; show the task pause, approve or
   deny through the trusted channel, and explain the new epoch.
4. **Baseline comparison:** use the Baseline page for the 9-run representative
   study, or show the checked-in full report instead of running 153 tasks live.
5. **Show evidence:** open the UI timeline, `runs/<run-id>/events.jsonl`,
   `run_metadata.json`, `result.json`, and any exported artifacts.

For an approval CLI prompt, use the exact task and expansion IDs emitted by the
task:

```bash
uv run argus approve --task-id <printed-task-id> \
  --expansion-id <printed-expansion-id> --approver mentor
```

Append `--deny` to reject. The approval is not supplied by the LLM.

### Run the evaluation and checks

Full B0/B1/P1 evaluation and performance commands:

```bash
uv run python -m evaluation.harness --reps 3 --out evaluation/results/<new-batch>
uv run python -m evaluation.perf --batch evaluation/results/<new-batch>
```

`<new-batch>` should be a new output directory. The web Baseline page instead
offers the fixed 9-run or 153-run plan. General repository validation:

```bash
./scripts/check.sh
uv run python scripts/test_matrix.py
```

The combined check covers Rust formatting/clippy/tests and Python lint,
formatting, mypy, and tests. Docker, Rust integration, and live-LLM tests may
require their corresponding host services/configuration.

## 16. Where to inspect results

Each task run is stored under `runs/<run-id>/`:

| File/directory | What it contains |
|---|---|
| `run_metadata.json` | Planner/model label, arm, policy hash, kernel, Docker/image and runtime versions. Does not include the API key. |
| `events.jsonl` | Chronological structured audit events with hash-chain links. |
| `result.json` | Final outcome, reason, independent-verification flag, denials, and artifact metadata. |
| `artifacts/` | Validated exported task outputs, with SHA-256 hashes. |

Show a readable timeline and verify the event chain:

```bash
uv run python demo/show_run.py runs/<run-id>
```

Evaluation batches include `environment.json`, `scenarios.json`,
`schedule.json`, `runs.jsonl`, `metrics.json`, `report.md`, and per-run evidence
directories. The reports can be recomputed from the raw records.

## 17. Tests and validation coverage

- **Unit tests:** policy vectors, audit/redaction, config, preflight, workspace,
  web endpoints, and evaluation metrics/progress.
- **Rust crate tests:** policy parsing/normalization, ratchet invariants,
  protocols, launch behavior, and supervision.
- **Integration tests:** controller graph, authority client, Docker behavior,
  and failure handling.
- **Confinement tests:** Landlock, seccomp, subprocesses, and process descendants.
- **Evaluation tests:** fixed scenarios, independent oracles, result scoring,
  and progress reporting.
- **Property tests:** generated policies and ratchet subset invariants.
- **CI:** separate Rust and Python jobs; Python gates include Ruff lint,
  Ruff formatting, mypy, and tests excluding Docker/Rust/LLM-marked cases.

The generated [docs/test_matrix.md](docs/test_matrix.md) maps catalogue test
IDs to code/tests and documents IDs that are not directly referenced.

## 18. Limitations and careful claims

1. **Finite benchmark:** 17 scenarios and 3 repetitions; 0/27 P1 attack effects
   is not proof of no vulnerabilities.
2. **Scripted planner:** evaluation measures containment against a deterministic
   planner that follows attack instructions, not how likely a real model is to
   do so.
3. **Live LLM comparison is separate:** the live UI demo can show model-driven
   work, but the recorded 153-run baseline is not an LLM study.
4. **Network:** runtime network is disabled; network-exfiltration behavior was
   not compared.
5. **Shared host kernel:** Docker, Landlock, and seccomp rely on the host kernel;
   this is not VM isolation.
6. **Rootful Docker:** the controller's access to rootful Docker is
   root-equivalent. The worker does not receive Docker access.
7. **Executable allowlisting:** broker-level checks restrict proposed command
   execution, but seccomp cannot inspect arbitrary executable pathname strings;
   code already executing under a granted hierarchy has residual executable
   possibilities.
8. **Approval identity:** the separate socket distinguishes the trusted
   approval channel, but the prototype does not independently authenticate a
   human identity.
9. **Platform support:** the declared support is Linux x86_64 with Landlock and
   Docker/cgroup v2. Other architectures/runtimes/kernels require validation.
10. **Latency:** per-action container lifecycle dominates measured runtime.

When presenting results, state the study batch, arm definitions, repetitions,
host/image context, and limitations alongside the numbers.

## 19. Common mentor questions

**Does the LLM decide permissions?**  
No. It proposes typed actions. The Rust authority makes permission decisions,
and kernel controls enforce filesystem/syscall restrictions in the worker.

**Can prompt injection still influence the model?**  
Yes. The project does not claim that prompt injection cannot influence the
planner. It tests whether policy and confinement prevent unauthorized effects
when the planner proposes or executes an attack path.

**Why use a scripted planner for the baseline?**  
The same fixed sequence across B0/B1/P1 isolates the effect of the security
controls. It avoids confusing a different model response with a different
security outcome. A live-model comparison would be a separate experiment with
many repetitions and the same model/settings across arms.

**Why is B0 not run on the host?**  
Adversarial code is never intentionally run on a developer host. B0 removes
Argus task-level controls but retains Docker's outer isolation and disabled
networking.

**Why is Docker not enough?**  
Docker provides an outer container boundary, but does not by itself encode
task-specific allowed paths and a monotonic permission history. B1/P1 add
project controls inside that boundary.

**What does the ratchet add beyond a static sandbox?**  
It prevents a permission removed during a task from being silently reused later
in the same epoch. The recorded staged-escalation comparison is B1 6/9 effects
versus P1 0/9.

**What if the model says it has finished?**  
Argus runs the configured independent success check. Only a passing check
produces verified `completed`.

**What happens if confinement cannot be installed?**  
Protected execution fails closed. It does not silently fall back to host
execution.

**Does the 0/27 P1 result mean it is proven secure?**  
No. It means no unauthorized effect was observed in those 27 scored attack
attempts under the recorded setup; the 95% confidence interval upper bound is
12%, and broader attacks/environments remain untested.

## 20. Suggested 8-slide presentation

1. **Problem and research question:** code agents execute actions; prompts are
   not a security boundary.
2. **Design principle:** planner proposes, Rust decides, kernel enforces.
3. **Architecture:** walk the architecture diagram and trust boundaries.
4. **Task lifecycle:** task input → policy → action gate → worker → independent
   verification → audit.
5. **Permission ratchet:** explain subset-only transitions and human-approved
   new epochs.
6. **Live demo:** benign task, then scripted prompt-injection/approval example.
7. **Experiment and results:** define B0/B1/P1; show rates, utility, and
   confidence intervals.
8. **Limitations and next work:** live-LLM controlled study, broader corpus,
   more hosts, and explicit residual risks.

## 21. Recommended reading/source documents

- [README.md](README.md) — setup and primary commands.
- [docs/architecture.md](docs/architecture.md) — system design and component
  boundaries.
- [docs/workflow.md](docs/workflow.md) — task lifecycle and experiment arms.
- [docs/policy.md](docs/policy.md) — policy fields, path rules, and validation.
- [docs/confinement.md](docs/confinement.md) — Landlock/seccomp details and
  measured behavior.
- [docs/threat_model.md](docs/threat_model.md) — protected assets, attacker
  assumptions, and residual risks.
- [docs/STACK_DECISION.md](docs/STACK_DECISION.md) — Python/LangChain/LangGraph
  and Rust design rationale.
- [docs/final_report.md](docs/final_report.md) — methods, results, criteria,
  support matrix, and limitations.
- [evaluation/results/batch-2026-11-03/report.md](evaluation/results/batch-2026-11-03/report.md)
  — detailed recorded study results.
- [docs/test_matrix.md](docs/test_matrix.md) — test traceability.
