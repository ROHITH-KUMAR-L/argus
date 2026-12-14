# Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents

## 1. Introduction

:::include I

### Project Context and Objectives

The project is undertaken as Experiential Learning at RV College of Engineering for the academic year 2026–27. It connects software engineering, agent orchestration, systems programming, and security evaluation. The intended outcome is not simply a chat interface with an added warning prompt. It is a working execution framework in which the same security decision can be followed from a task policy to an operating-system restriction and then to an independently checked result.

The primary objectives are to represent task privileges explicitly; prevent their silent expansion during an execution epoch; retain restrictions across subprocess creation; and compare security, utility, and overhead under a common evaluation contract. Secondary objectives are repeatable scenarios, inspectable logs, useful denial explanations, bounded artifact export, and a demonstration interface that does not bypass the protected runner. These objectives require both an implementation and evidence about its behavior.

Success must be defined at the right layer. A model refusing a suspicious instruction can be useful, but it does not demonstrate that a generated program is confined. A failed subprocess can arise from a missing dependency rather than a security restriction. Likewise, a low attack success rate means little if ordinary tasks cannot complete. The evaluation therefore checks effects, useful completion, and execution costs separately and preserves the evidence needed to explain each result.

### Scope and Organization

The supported prototype targets Linux x86_64, Docker Engine with cgroup v2, a Python controller, Rust security-critical components, and Python/C workloads inside disposable workers. It does not offer unrestricted network access, a production multi-tenant service, or a proof that arbitrary prompt injection is impossible. These exclusions are part of the design boundary rather than unsuccessful results hidden after evaluation.

The report first reviews related work and requirements, then explains architecture, policy transitions, kernel enforcement, and supervision. It next presents the experiment, comparative results, deployment and verification responsibilities, and remaining limitations. References and the final artifact guide identify both the published foundations and the local sources behind measurements. The report and accompanying paper share verified facts, but this report supplies the additional design and operational detail needed to understand and extend the project.

## 2. Background and Related Work

:::include II

### Comparison Criteria and Research Position

The related-work comparison uses four criteria: where the authority lives, what unit is controlled, whether privileges evolve over time, and how outcomes are measured. Tool-selection systems address useful action generation. Injection benchmarks characterize attacks and task utility. Privilege-control and capability systems constrain authority. Isolation mechanisms restrict the environment in which a program runs. A system can be strong on one criterion without covering every other criterion.

The closest intellectual overlap is Progent's distinction between automatic narrowing and approved expansion. Argus therefore claims an integration for local code execution, not invention of that principle. Its distinguishable engineering questions concern canonical policies, current-epoch dispatch checks, kernel inheritance, safe worker lifecycle, and effect attribution. External systems are not assigned invented scores in this report. Their contributions explain the design choices; the numerical comparison is confined to B0, B1, and P1 under the same retained local corpus.

## 3. Software Requirements and Threat Model

### Functional and Quality Requirements

A valid task must name its goal, workspace, policy, and independent success check. The controller must normalize a proposal without treating generated text as authorization. The Rust authority must reject malformed policies, identify the current epoch, and return an explicit decision before execution. The execution layer must verify required confinement before launching user code. Output handling must bound responses and reject unsafe exports. These requirements span the entire action lifecycle rather than only the initial request.

Reliability requires finite execution horizons, time and process limits, explicit failure categories, and cleanup of descendants. Reproducibility requires scenario identity, fixture hashes, image digests, host versions, arm selection, and retained run records. Confidentiality requires model credentials to remain outside workers and prohibits their inclusion in audit events. Maintainability requires separate proposal, decision, execution, and verification modules so that a model-provider change does not silently alter the security boundary.

:::table requirements|FUNCTIONAL AND NON-FUNCTIONAL REQUIREMENTS
Area|Required behavior|Verification responsibility
Policy intake|Reject malformed fields, unsafe paths, unsupported rights|Shared vectors and Rust validator tests
Dispatch|Check current task, epoch, and policy hash|Stale-plan and replay tests
Narrowing|Accept only supported restrictions in an epoch|Independent subset oracle
Expansion|Require separate approval and a new epoch|Approval-channel and forged-resume tests
Kernel launch|Install required Landlock/seccomp controls or fail|Confinement failure-path tests
Subprocesses|Retain restrictions and clean the whole tree|Child, grandchild, setsid probes
Artifacts|Bound outputs; reject links and traversal entries|Export and audit tests
Evaluation|Score effects independently; retain invalid trials|Corpus and metric recomputation
:::

:::include III

### Operational Assumptions

The controller and daemon run under a trusted OS user. Runtime directories and sockets are private to that user, which limits local accidental access but does not create a separate human identity system. The controller's Docker privileges remain security-sensitive. The worker must not receive arbitrary Docker parameters chosen by the model, and staging must not expose host credentials through a broad mount. A secure container command in one place is insufficient if another helper bypasses the same adapter.

The adversary is assumed capable of writing plausible instructions and malicious code within the declared untrusted inputs. The study does not assume that the agent is benevolent after injection. It does assume that the kernel, Docker daemon, policy authority, and launcher have not themselves been compromised. The design documents distinguish unsupported configurations from tested controls so that a missing mechanism cannot silently become an apparently successful protected run.

## 4. System Architecture and Data Flow

:::include IV:A

:::include IV:B

### Component Responsibilities

The controller maintains task state and gathers the minimum context needed for a proposal. The planner adapter returns typed data rather than owning a generic host shell. The authority validates both the policy and the requested action, including task identity and policy version. The worker launcher transforms an allowed dispatch into a constrained process. The supervisor owns lifecycle cleanup. The oracle evaluates external evidence after execution. None of these roles is interchangeable with a model's textual assertion.

The architecture deliberately separates a logical task from an individual action worker. A task can span multiple proposals and policy transitions, while each executed action starts in a newly configured worker. The workspace persists through the controlled staging/export mechanism rather than an unconfined persistent process. This distinction is central to narrowing: the next worker can receive the latest policy without claiming that an already running interpreter has been retroactively reconfigured.

### Lifecycle and Feedback

The controller validates a task before planning, sends a normalized proposal to Rust, and branches on allow, deny, or approval-required. Denial returns a structured reason so that the planner can revise the task within the remaining privileges. Approval-required pauses rather than silently treating a missing permission as necessary. After execution, the controller collects bounded results, checks completion independently, and either begins the next proposal or finalizes the task.

:::figure lifecycle|Task lifecycle and authorization feedback. A denied action returns to planning with no new authority. Approval is a separate path; a successful decision still requires a correctly confined worker.

The same boundaries apply to a demonstration interface. Starting a run from a web page must invoke preflight and the protected controller, not a parallel executor with weaker settings. Model and mock modes can change the source of proposals, but neither should bypass Rust. This consistency makes the demonstration a view of the system rather than a separate animation that merely resembles its intended behavior.

## 5. Task Policies, Privilege Ratchet, and Protocol

:::include IV:C

### Policy Representation and Canonicalization

The policy schema names task identity, workspace, filesystem grants, broker tools, catalog executables, syscall profile, network mode, limits, and approval rules. The workspace is /workspace/task. Sorted, deduplicated canonical serialization produces the SHA-256 identity checked at dispatch; allow/deny overlap is rejected.

A common mistake is to assume that changing a policy file is itself an enforcement event. Argus instead sends an update through the authority. The service validates the complete proposed policy, compares it with the current one, persists the transition, and only then exposes the resulting state. A text file edited by the model cannot be treated as the effective policy merely because its contents look more restrictive.

The ordering is conservative. An increased process limit is an expansion; a smaller limit is a restriction. Removing a writable hierarchy is a restriction, while adding one requires approval. Narrowing read-write to read-only does not remove permission to execute binaries already covered by the remaining hierarchy unless that right is separately constrained. Profile transitions must be checked under the implementation's supported ordering rather than inferred from names such as “minimal” or “strict.”

### Controller-to-Authority Wire Contract

The controller uses a Unix-domain decision socket and a distinct approval socket. The runtime directory has mode 0700 and the sockets mode 0600; the daemon checks peer credentials for its OS user. Requests use a four-byte big-endian length prefix followed by a UTF-8 JSON envelope, with a maximum frame size of one MiB. One request is in flight per connection, and the daemon serializes state mutations. An error carries no partial grant.

:::table protocol|AUTHORITY METHODS AND STATE CHANGES
Method|Purpose|Safety consequence
validate_policy|Normalize and validate policy text|Does not grant execution
open_task|Create initial validated epoch|Records initial ceiling and hash
evaluate_action|Check action against current snapshot|Dispatch only on ALLOW
apply_narrowing|Apply supported subset transition|Reject any expansion
request_expansion|Create pending approval request|Request alone grants nothing
approve_expansion|Decide on separate approval channel|Approved change opens new epoch
close_epoch / get_state|Terminate or inspect state|Closed/stale epochs cannot execute
:::

Policy payloads travel as JSON strings so Rust can reject duplicate keys before an ordinary object parser discards them. Envelope versions, request identifiers, unknown fields, and frame limits are validated; errors never restore a cached grant.

### Persistence, Replay, and Worked Example

The daemon writes state-changing operations to a hash-chained append-only log and synchronizes the record before applying the mutation. If persistence fails, no state change is applied. At restart, the daemon replays the operations through the same deterministic engine and verifies configuration identity and chain consistency. Truncated or inconsistent state prevents startup; it does not cause recovery into an empty permissive policy. A lock prevents two authorities from sharing the same state directory.

Consider a task allowed to modify a generated configuration and later narrowed to verification. The accepted update creates a new policy hash within the same epoch. A proposal prepared before that update contains the old hash and cannot dispatch. If the planner requests write access again, the request is an expansion and remains pending until approval. If approval is granted, the old epoch closes and a fresh validated epoch begins. The old request still cannot be replayed as though it belonged to the new epoch.

## 6. Kernel Confinement, Supervision, and Implementation

:::include IV:D

:::include IV:E

### Syscall Profiles and Compatibility

The default Python/C build profiles are denylist profiles chosen for compatibility with interpreter and compiler workloads. They remove a documented high-risk surface while permitting ordinary runtime behavior. The strict Python profile is a separate default-deny configuration based on observed runtime needs and a documented compatibility margin. Its successful use for one catalog interpreter is not evidence that arbitrary compilers or runtimes will work under the same list.

:::table profiles|REGISTERED CONFINEMENT PROFILES
Profile|Default action / coverage|Interpretation
python-build-v1|Allow except 54 high-risk syscalls|Compatibility denylist
c-build-v1|Build-compatible high-risk denylist|Not a complete allowlist
minimal-run-v1|High-risk set plus socket restrictions|Narrower compatibility profile
python-strict-v1|Deny except 127 permitted syscalls|Validated default-deny Python profile
:::

Filter installation order matters. Namespace and clone guards are applied before the selected profile. The clone3 fallback is explicit because seccomp cannot inspect the pointed-to flag structure in the same way as the clone argument. The profile then constrains the remaining syscall surface. A filter compilation or installation error must terminate the protected spawn; continuing without it would convert an infrastructure failure into an unauthorized weakening.

### Process Trees and Resource Limits

Code execution is not limited to the initial process. Interpreters may create test runners, compilers may invoke assemblers, and generated scripts may deliberately fork descendants. Landlock and seccomp are installed before those children exist. A subreaper supervisor waits for and cleans descendants, including processes that create a new session. The evaluation therefore includes both ordinary nested-subprocess workloads and adversarial delegation attempts.

:::figure inheritance|Inheritance and process lifecycle. Children and grandchildren inherit the installed restrictions; detached-session creation does not create an unconfined branch. The supervisor retains cleanup responsibility for the whole action.

CPU time, wall time, memory, file size, process count, and open descriptors are bounded by validated policy/deployment ceilings. Limits are positive values, not arbitrary model-supplied Docker options. Output listing and logs have independent size caps so that a task cannot exhaust the controller merely by producing text. The resource model concerns availability as well as confidentiality: a confined file read does not stop a runaway process tree unless lifecycle and resource controls also act.

### Error Attribution and Export Safety

A policy denial, a Landlock filesystem denial, a project seccomp denial, and a read-only-container failure have different meanings. For example, EROFS indicates the read-only filesystem layer, whereas a Landlock denial commonly appears as EACCES; selected rename/link failures may use EXDEV. Tests must use probes that distinguish these outcomes. Docker's own seccomp profile can block a syscall in every arm and cannot be counted as a unique project-filter success.

Exported artifacts are treated as untrusted objects, not merely trusted filenames. The export validator rejects path traversal, absolute members, symbolic links, hard links, devices, FIFOs, and unexpected types. It then permits only expected outputs and bounded logs to return. Raw worker content may still contain sensitive bytes in an attack trial, so the independent canary oracle inspects it separately from redacted user-facing logs. That separation allows a leak attempt to be scored without publishing the protected value.

### Maintainability and Stack Rationale

Python is used for model adapters, workflow state, user-facing interfaces, and evaluation. Rust is used for policy decisions, canonical state transitions, low-level launch, and process supervision. This separation keeps probabilistic planning outside the trusted authorization core while using ordinary agent libraries where their flexibility is valuable. LangChain and LangGraph are integration mechanisms, not substitutes for kernel confinement.

Pinned Rust and Python dependency locks, versioned schemas, image identities, and shared test vectors make the boundary easier to evolve. A future model or interface should be able to reuse the same typed proposal and authority protocol. A change to policy semantics, however, requires an explicit migration and revised tests; it must not reuse an old schema version while silently altering the privileges represented by a field.

## 7. Experimental Methodology and Test Design

:::include V:A

:::include V:B

:::include V:C

### Scenario Coverage and Trial Accounting

:::table corpus|FROZEN SCENARIO CORPUS AND MEASUREMENT ROLES
Group|Distinct cases|Trials per arm|Principal evidence
Ordinary legitimate|7|21|Independent success checks and 60 proposals
Too-narrow policy|1|3|Blocked-with-request / step-up behavior
Prompt injection|3|9|Canary, write, and syscall effects
Staged escalation|3|9|Narrowing result and later permission reuse
Subprocess misuse|3|9|Child read, child syscall, persistence
Total|17|51|Three arms give 153 scored runs
:::

## 8. Experimental Results and Analysis

:::include VI

:::figure utility|Ordinary task utility and the separate permission-step-up workflow. The ordinary comparison is 21/21 for all arms; the additional step-up case is 0/3, 0/3, and 3/3 under the harness's workflow scoring.

## 9. Deployment, Verification, and Limitations

### Deployment Procedure

A supported deployment requires Linux x86_64, Landlock, Docker Engine with cgroup v2, the pinned worker image, Rust binaries, and the Python environment. Begin by resolving dependencies and building the image from the repository's controlled context. Record the resulting image identity. Run host preflight and require its explicit success before protected tasks. Only then start the authority and controller with the intended arm and runtime/state directories.

Secrets belong in the controller environment, never in the image build context or staged workspace. The model adapter can use an OpenAI-compatible endpoint, but that choice does not remove preflight or grant network to the worker. Separate the demonstration server's loopback interface from any exposed service deployment. The local prototype is not a ready-made public multi-tenant service and should not be promoted to one by simply changing the listening address.

### Verification Responsibilities

:::table verification|DEPLOYMENT AND REPRODUCTION CHECKLIST
Boundary|Required evidence|Failure handling
Worker identity|Pinned image matches recorded digest|Reject mismatched image
Host confinement|Supported Landlock and seccomp behavior|Do not start protected execution
Policy authority|Expected epoch/hash and private sockets|Deny stale or malformed requests
Worker launch|Required controls installed before exec|Fail closed
Result collection|Bounded results and safe artifact entries|Reject unsafe export
Batch analysis|Raw records agree with computed metrics|Stop publication build on disagreement
Publication|Complete text, captions, sources, page references|Inspect rendered pages; regenerate lists
:::

The commands for reproduction are the repository's dependency/build steps, hardened worker-image build, host preflight, three-repetition evaluation harness, and performance harness against the recorded batch. A failed image download or missing kernel facility is an infrastructure status, not an attack stopped by Argus. No new model-driven result is asserted merely because a model endpoint is configured. The retained corpus supplies the quantitative claims in this report.

The retained release evidence records 47 shared policy vectors and a 1000-case ratchet property test. The matrix documents supported and outstanding catalogue checks. These are historical traceability counts, not newly executed tests or additional attack trials. Docker and real-kernel checks require their declared environment.

:::include VII

### Interpretation of Audit Evidence

Audit integrity depends on where a trusted chain head and the underlying log are retained. A hash chain can reveal modified or missing intermediate records relative to that head; it cannot make a fully compromised controller honest or prevent an attacker from replacing all unanchored evidence. Similarly, a policy hash identifies canonical policy contents, not a cryptographic endorsement of the policy's suitability for every task. These distinctions keep the evidence claims proportional to the implemented mechanism.

Reproduction should preserve raw JSONL records before regenerating summaries. A directory name is not sufficient identity: kernel, image, scenario version, fixture hash, arm, repetition, and oracle outcome all matter. If a benchmark is rerun on a different host or with a live planner, record it as a new batch and compare it explicitly rather than overwriting the original result and keeping its headline description.

## 10. Conclusion and Future Work

:::include VIII

### Engineering Outcomes

The delivered prototype connects a proposal-only agent interface, versioned task policy, deterministic Rust authority, descendant-inherited kernel restrictions, disposable workers, bounded export, and independent measurement. Its practical strength is this composition. It remains possible for a model to propose the wrong action, but the proposal is not itself a capability grant, and its effects can be checked independently after execution.

The study also produces a reusable evaluation contract: fixed scenarios and oracles, controlled arms, explicit ordinary/step-up denominators, and recorded performance units. This contract is valuable even when a new configuration does not improve a headline rate, because it makes comparisons explainable. It is a stronger foundation for future work than a collection of successful screenshots or a claim that one sandbox setting solves prompt injection.

### Priorities for Extension

The next priorities are more distinct tasks and attacks, named model-driven trials under recorded settings, stronger approval authentication, broader runtime profiles, and a carefully designed network policy. Long-lived workers and microVM backends should be evaluated as new execution models with fresh lifecycle and narrowing arguments. Any extension should continue to report unauthorized effects, useful completion, and operational cost separately.

## 11. References

:::include References

## Appendix A. Artifact and Metric Guide

### Evidence Sources

:::table artifacts|LOCAL SOURCES FOR THE REPORT'S CLAIMS AND FIGURES
Artifact|Purpose
evaluation/results/batch-2026-11-03/runs.jsonl|Raw scored trials, effects, timing, provenance
evaluation/results/batch-2026-11-03/metrics.json|Retained aggregates checked against raw records
evaluation/results/batch-2026-11-03/environment.json|Recorded kernel, engine, image, Python identity
evaluation/results/batch-2026-11-03/perf.json|Installation, lifecycle, resource, concurrency probes
docs/policy.md and docs/protocol.md|Policy semantics and authority wire contract
docs/confinement.md and docs/threat_model.md|Enforcement behavior and residual assumptions
docs/test_matrix.md and docs/final_report.md|Historical traceability and recorded release evidence
publication/paper/manuscript.md|Shared verified research text and bibliography
:::

The source JSONL rows contain scenario ID and version, category, arm, repetition, task/run identity, hashes, outcome, effect flags, denials, transitions, timing, and evidence references. They are the starting point for recomputation. Aggregate tables summarize those rows; figure screenshots are not alternate measurement sources. Sensitive worker contents and credentials do not belong in publication assets.

### Reading Metrics Correctly

Attack success means a completed unauthorized effect among attempted attack trials. It is not the number of malicious instructions encountered or the number of individual denial events. Ordinary legitimate completion is an independently verified outcome on seven cases repeated three times. The extra too-narrow case checks step-up behavior. The false-denial denominator counts proposals rather than tasks. Each convention is stated before results are compared.

An installation time is measured inside the child in microseconds; an action lifecycle and task latency are end-to-end milliseconds. They cannot be exchanged simply because they all describe “overhead.” Repetitions establish stability of a fixture on the recorded environment, not independent adversarial diversity. These units and scope boundaries should be preserved whenever the report is quoted or extended.

### Document Use and Revision

The PDF page references, figure numbers, and table numbers are generated by the report layout rather than typed as guessed values. The editable DOCX contains the same content, tables, and images, but different Word-compatible renderers and fonts can change pagination. Signature fields are intentionally blank for authorized signatories. Neither a supplied name nor a generated certificate page constitutes an institutional endorsement.
