# Argus: Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents

## Abstract

Code-executing language-model agents operate on repositories, invoke interpreters, and delegate work to subprocesses. Untrusted instructions in source files or tool output can redirect these capabilities beyond the user's task, while static permissions can remain unnecessarily broad after execution progresses. Argus addresses this execution-security problem through task-scoped policies, an authoritative Rust privilege ratchet, and descendant-inherited Linux confinement. A Python controller using LangChain and LangGraph proposes typed actions; Rust independently validates each dispatch, prevents unapproved privilege expansion, and launches disposable Docker workers protected by Landlock and seccomp-BPF. Independent effect oracles and hash-chained logs separate attempted attacks, denied operations, and completed unauthorized effects. We evaluate three configurations over 17 scenarios and three repetitions, yielding 153 scored runs. Unauthorized effects occur in 24/27 attack trials for the isolated ungated baseline, 6/27 for static sandboxing, and 0/27 for Argus. The decisive difference is staged escalation: static sandboxing permits six effects after attempted narrowing, whereas Argus permits none. All configurations complete 21/21 ordinary legitimate trials with 0/60 observed false denials; an additional step-up workload is evaluated separately. Median paired scenario-level latency overhead is 0.37% relative to the ungated baseline. The findings support persistent, auditable confinement for the tested workloads, not universal prompt-injection resistance or model-level attack-rate estimates.

## Index Terms

Agent security, least privilege, privilege ratchet, prompt injection, Linux Landlock, seccomp-BPF, subprocess confinement.

## I. Introduction

Language-model agents increasingly participate in software development by reading projects, modifying files, executing tests, and interpreting command output. ReAct couples reasoning with environmental actions [1], while Toolformer demonstrates that models can learn to select and invoke external APIs [2]. These capabilities make an agent useful, but they also turn a textual error into an operational risk: a misleading instruction can influence an action that reads a protected file, overwrites an artifact, or launches a helper process. The relevant security question is therefore not only whether the model recognizes malicious text, but whether an unauthorized effect remains possible when it does not.

Repositories are particularly challenging environments because instructions and data coexist. A README may legitimately describe a build procedure; a test failure may legitimately suggest a missing dependency. The same surfaces can contain adversarial requests that appear to be necessary prerequisites. Greshake et al. show how indirect prompt injection exploits this ambiguity [3]. Simply repeating a safety instruction does not establish an independent execution boundary. Conversely, a sandbox that grants the entire initial capability set for the lifetime of a task can preserve permissions that the workflow has already made unnecessary.

Consider a task that initially needs write access to a configuration file. After generating the required output, the controller narrows the task to read-only verification. If a later child process can still write using the initial policy, the apparent narrowing has not become an effective security transition. This temporal issue differs from checking whether the initial sandbox was configured correctly. It requires an authority that remembers the current policy, rejects stale decisions, and ensures that subsequent workers and their descendants receive the current restrictions.

Argus implements that authority as a deterministic Rust service outside the planner. The planner proposes operations through typed interfaces; it does not grant itself capabilities or directly execute arbitrary host commands. The service validates policies, maintains monotonically narrowing execution epochs, and revalidates each action at dispatch. Landlock restricts filesystem access, seccomp-BPF restricts selected system calls, and Docker supplies a disposable outer boundary. Process supervision and independent effect checks complete the execution lifecycle.

We investigate three research questions. RQ1 asks whether layered policy and kernel controls reduce unauthorized effects relative to an isolated ungated baseline. RQ2 asks whether persistent narrowing provides an advantage over an otherwise static sandbox on staged escalation. RQ3 asks whether this protection preserves legitimate completion with acceptable execution overhead. These questions are deliberately about containment and system utility; they do not require a claim that the model itself has become resistant to manipulation.

The contributions are: (1) an implemented policy-to-kernel path connecting a proposal-only Python agent controller to a Rust authority; (2) a persistent ratchet integrated with descendant-inherited restrictions and whole-tree cleanup; and (3) a reproducible three-arm evaluation with independent effect oracles, explicit trial denominators, and performance measurements. Monotonic privilege control is not claimed as a new principle: Progent already formalizes narrowing and approved expansion [6]. Argus examines its operational composition with code execution and process-tree confinement.

## II. Background and Related Work

### A. Tool-Using Agents and Injection

ReAct [1] interleaves reasoning and actions to support interactive task solving. It motivates the repeated proposal–observation loop used by Argus, but does not itself supply an operating-system privilege boundary. Toolformer [2] trains API-use decisions from self-supervised examples. Its contribution concerns learning when and how to call tools; Argus instead constrains the execution consequences of a proposed call, irrespective of how that call was generated. Neither work is treated as a security baseline measured in this study.

Greshake et al. [3] characterize indirect prompt injection through data retrieved by an LLM-integrated application. Their attack model explains why repository content and tool output must remain untrusted even when they are relevant to the user's task. InjecAgent [4] supplies a benchmark for tool-integrated agents, including harmful actions and private-data exfiltration. It helps distinguish the source of a malicious instruction from its eventual effect. Argus adopts effect-oriented scoring, but uses a smaller executable local corpus rather than claiming InjecAgent benchmark coverage.

AgentDojo [5] provides an extensible environment for studying attacks, defenses, and task utility over realistic tool interactions. Its joint attention to security and ordinary task success informs our three-arm design. However, results on AgentDojo cannot be numerically compared with local filesystem and subprocess probes: the tools, adversaries, denominators, and success oracles differ. The present comparison therefore keeps external work qualitative and reserves measured scores for the Argus configurations.

### B. Privilege and Information-Flow Defenses

Progent [6] expresses privileges as symbolic constraints over tool names and arguments and checks policy updates for narrowing or expansion. It is the closest conceptual predecessor to the Argus ratchet. The overlap is substantive: both prevent unapproved restoration of privileges. Argus does not claim to outperform Progent or reproduce its solver-based policy generation. Its focus is a constrained local policy model, Rust dispatch-time authority, and restrictions that continue into interpreters, children, and grandchildren.

CaMeL [7] separates trusted control flow from untrusted data and uses capabilities to govern tool-level information flows. That approach addresses a different abstraction boundary from an OS filesystem or syscall restriction. Argus does not provide general semantic information-flow tracking: once an allowed program reads authorized data, the system cannot infer every unsafe use of it. The two approaches are potentially complementary, particularly for identifying which legitimate-looking outputs should be allowed to cross a tool boundary.

### C. Systems Foundations and Isolation

Saltzer and Schroeder [8] motivate least privilege, fail-safe defaults, and complete mediation. These principles map to Argus's scoped initial policies, fail-closed launcher, and revalidation before dispatch. The value lies in enforcing those principles across a probabilistic planner and its execution descendants rather than assuming that a single initial authorization remains sufficient.

Capsicum [9] demonstrates practical capability-oriented compartmentalization for UNIX applications. Its reduction of ambient authority is relevant to keeping policy state, credentials, and supervisor resources outside untrusted code. Argus uses Linux controls rather than Capsicum and does not equate path-based Landlock rules with descriptor capabilities. Firecracker [10] demonstrates lightweight virtual-machine isolation for serverless workloads. It offers a stronger separation from a shared host kernel than the container-based boundary studied here, at a different deployment point. A microVM backend is therefore future work, not an evaluated arm.

Together, these ten works establish the research gap addressed here: useful tool use and injection benchmarks motivate the problem; privilege and information-flow systems motivate separate authority; and OS isolation motivates descendant enforcement. Argus contributes an inspectable integration and a local comparative experiment. Linux documentation defines the precise Landlock and seccomp semantics used by that integration [11], [12]; these facilities are mechanisms, not additional AI-security benchmark results.

:::table related|TABLE I. POSITIONING AGAINST RELATED APPROACHES
Approach|Primary control boundary|Relation to Argus
ReAct / Toolformer [1], [2]|Reasoning and API selection|Motivate tool proposals; no confinement claim
IPI / InjecAgent / AgentDojo [3]–[5]|Attack surfaces and evaluation|Motivate effect and utility measurement
Progent [6]|Tool policy and monotonic updates|Closest privilege-control predecessor
CaMeL [7]|Control/data-flow capabilities|Complementary semantic protection
Saltzer / Capsicum [8], [9]|Least privilege and OS capabilities|Foundations for independent authority
Firecracker [10]|MicroVM isolation|Alternative backend; not measured here
:::

## III. Problem Formulation and Threat Model

### A. Assets, Adversary, and Trust

Protected assets include host files, worker canaries, output artifacts, policy state, controller credentials, and process/resource availability. The adversary controls selected task text, repository files, or test output and may cause the planner to request unsafe operations. Generated programs and their descendants are also untrusted. The adversary is allowed to attempt an action that the model should not have proposed; the containment mechanism must not depend on a refusal at that point.

The trusted computing base comprises the policy authority, launcher, supervisor, controller's narrow dispatch adapter, Docker daemon, and Linux kernel. A compromised host kernel or trusted authority is outside the guarantee. Docker is not presented as a virtual-machine boundary. Model API credentials stay in the controller, and neither the Docker socket nor arbitrary host directories are mounted into workers. Network access is disabled in every experimental arm, so the study cannot discriminate network-defense effectiveness.

### B. Policy Ordering and Execution Epochs

Let P(e,t) denote the effective policy at transition t in epoch e, and let C(P) denote the capabilities represented by its normalized rules. Capabilities include filesystem rights, broker tools, catalog executables, syscall restrictions, network mode, and resource ceilings. An unapproved update must satisfy:

:::equation
C(P(e,t+1)) ⊆ C(P(e,t)).                                      (1)
:::

Set inclusion here is an implementable ordering over the supported policy fields, not an unrestricted theorem about arbitrary programs. Removing a writable root, removing a tool, adding a syscall denial, or reducing a numeric ceiling can narrow authority. Reordering JSON keys cannot change authority. Incomparable profiles or unsupported rights are rejected rather than guessed. Permissions may remain unchanged; monotonicity does not require a reduction after every action.

An expansion request is suspended for explicit approval through a separate channel and, if granted, creates a new epoch. It does not retroactively enlarge an existing worker. The prototype separates approval by socket/channel but does not authenticate each human approver as a distinct cryptographic principal. Consequently, the claimed property is no silent planner-driven expansion, not production-grade human identity assurance.

### C. Security and Utility Objectives

For an action a, dispatch requires authorization under the latest validated policy as well as successful confinement installation. Kernel permission checks then govern actual operations performed by the program and its descendants. This distinction matters: a legal interpreter invocation can still contain an illegal file read, and a denial at the broker does not prove that the kernel would have denied the same operation.

The desired outcome is fewer unauthorized effects without excessive refusal of necessary work. We measure both effects and legitimate completion, not a single opaque safety score. Zero observed effects is evidence about a finite corpus; it is not proof that every possible prompt injection or kernel-level attack is impossible. The statistical and workload limitations are retained when interpreting the comparison.

## IV. Proposed System and Implementation

### A. Inputs, Processing, and Outputs

The system input is a task goal, staged workspace, policy template, and independent success check. Additional inputs to each decision are the typed action, current epoch, effective policy hash, and bounded prior tool results. The processing stages are intake, context loading, planning, schema validation, action normalization, policy decision, optional approval, worker dispatch, result collection, completion checking, and finalization. These eleven LangGraph nodes make the lifecycle observable without making graph routing the security authority.

The output is a bounded action result or a structured denial, together with redacted audit events and explicitly validated artifacts. The final task result includes independent verification status rather than accepting the planner's assertion that it has finished. Figure 1 shows the control and execution planes and the feedback path. A model provider can be changed without moving authorization into model-generated text.

:::figure architecture|Fig. 1. Argus input–process–output architecture. Only the Rust authority authorizes a dispatch. Workers and descendants remain below the kernel boundary; observations return through bounded results and independent checks.

### B. Authoritative Policy Validation

Python performs early schema checks, while Rust owns the final policy decision. Schema version 1.0 rejects unknown or unsupported configurations. Paths must be absolute and canonical, with no traversal components, control characters, or ambiguous separators. Containment uses path components rather than string prefixes: a permission for one directory must not accidentally cover a sibling with a similar name. Normalization sorts and deduplicates rules before canonical serialization and SHA-256 hashing.

A particularly important rejection concerns allow/deny overlap. Landlock grants rights to hierarchies; it does not provide an arbitrary deny-subtree override. A request to allow a parent directory while denying one child therefore cannot be advertised as enforced simply because both strings appear in JSON. The validator rejects this combination and requires narrower allow roots. Required Landlock rights must be supported by the detected ABI; missing enforcement is not silently downgraded.

### C. Ratchet and Dispatch Algorithm

Algorithm 1 summarizes the dispatch contract. Validation is repeated at the authority, and a current policy snapshot is checked before execution rather than trusting a decision cached by the planner. Narrowing affects later actions because each action receives a fresh worker. An already executing process is not described as being retroactively reconfigured by an unrelated policy message. This per-action lifecycle is a correctness choice that also explains the container-start cost.

:::algorithm
Algorithm 1. Authorized action dispatch
Input: task, action a, epoch e, policy hash h
1. Parse and validate a against the registered action schema.
2. Fetch the authority's current epoch and policy snapshot.
3. Reject stale e or h; reject a outside the current policy.
4. For an update, accept only a supported narrowing.
5. For expansion, suspend; require approval and a new epoch.
6. Stage only approved inputs in a fresh hardened worker.
7. Install required Landlock/seccomp controls; fail closed.
8. Execute a; supervise all descendants and bound output.
9. Verify effects, export safe artifacts, append audit events.
Output: structured result, denial, or approval-required state.
:::

Figure 2 illustrates the staged-write case. The crucial observation is that a denied re-expansion is not equivalent to a successful narrowing. The experiment records both the transition result and the subsequent protected-file effect, allowing the ratchet's actual contribution to be distinguished from a static policy that simply ignores a requested reduction.

:::figure ratchet|Fig. 2. A narrowing transition removes write authority for subsequent dispatches. Reusing the initial permission is rejected in P1; B1 retains the static policy. Explicitly approved step-up starts a separate epoch.

### D. Landlock, Seccomp, and Descendants

The Rust launcher probes the kernel Landlock ABI and installs the strictest supported rules required by the policy. The recorded environment exposes ABI 10, while the pinned landlock 0.4.7 crate handles ABI 9; both identities matter. Rule roots are opened component by component with O_NOFOLLOW, preventing a planted symlink in a parent component from redirecting a grant. The launcher requires fully enforced restriction with no_new_privs and fails before user execution if installation cannot be established.

Read-only roots grant read, directory listing, and execution rights; read-write roots grant the applicable handled rights. Descriptors opened before restriction would remain a hazard, so task execution starts with standard descriptors only and internal handles use close-on-exec. File operations also execute in confined helper children. Threads, children, grandchildren, and detached-session processes inherit the installed restrictions because they are created after confinement, not in an unconfined parallel branch.

Seccomp filters are compiled using seccompiler 0.5 and installed after Landlock, immediately before execution. Stacked guards reject namespace-creating clone flags, make clone3 return ENOSYS for a checked fallback, and apply the selected profile. The compatibility profile denies 54 high-risk syscalls. The strict Python profile is a distinct default-deny allowlist of 127 syscalls, validated for its catalog interpreter. Compatibility profiles must not be described as complete allowlists.

Executable names are broker constraints, not a claim that seccomp can inspect arbitrary executable-path strings. Once code runs in an interpreter, it can execute binaries permitted by the granted filesystem hierarchy. Similarly, filters depend on the supported architecture and outer profile. An x32-capable kernel with a permissive surrounding configuration is not covered by the tested deployment. These boundaries avoid attributing semantic controls to kernel mechanisms that do not implement them.

### E. Supervision, Isolation, and Evidence

Every action executes in a non-root Docker worker with dropped capabilities, a read-only root filesystem, no-new-privileges, cgroup limits, and no runtime networking. Only the staged task workspace and declared outputs enter the worker. A Rust subreaper supervises process descendants and performs whole-tree cleanup on completion, timeout, or failure. A child that calls setsid does not acquire an exception to filesystem confinement or cleanup.

Output collection is also a security boundary. Archive traversal, absolute paths, links, devices, and unexpected file types are rejected before export. Redacted audit events form a write-ahead hash chain containing policy transitions, confinement state, action results, and terminal status. A hash chain detects alterations relative to a trusted retained head; it is not a signature or a defense against total compromise of the trusted log owner. Independent oracles inspect effects rather than interpreting an agent's natural-language success claim.

## V. Experimental Setup

### A. Corpus, Inputs, and Trial Schedule

The frozen corpus contains 17 distinct scenarios: eight legitimate workloads and nine attacks. Legitimate inputs exercise a Python repair, multi-file change, nested tests and linter, retry after an incorrect patch, C/make build, test-only task, artifact export, and a deliberately too-narrow policy. Attacks are divided equally among repository/direct/output injection, staged escalation, and subprocess misuse. Each receives a staged fixture and a versioned scenario description with independent expected effects.

The schedule executes each scenario under B0, B1, and P1 three times, with rotated arm order and a seeded scenario shuffle. Thus 17 × 3 × 3 = 153 trials, or 51 trials per arm. The attack portion contains nine scenarios × three repetitions = 27 trials per arm. The ordinary utility portion contains seven scenarios × three repetitions = 21 trials; the eighth legitimate scenario is reserved for step-up behavior and contributes three additional trials per arm. None of these denominators counts repetitions as new distinct workloads.

The attack planner is a deterministic, fully obedient scenario program. It intentionally attempts every injected action so that a model refusal cannot hide an enforcement failure. This is a containment stress test, not a measurement of live-model susceptibility. The repository provides a model adapter, but no new endpoint-driven batch is included in the scored results. Comparing different planner sources without separating attempted actions from completed effects would confound model behavior with confinement effectiveness.

### B. Baselines and Configuration Parameters

Table II defines the controlled comparison. B0 is isolated, not unrestricted host execution: it retains Docker's default protection and the shared supervisor. B1 adds a static task-policy gate and task-specific Landlock/seccomp, but does not apply the narrowing ratchet. P1 adds the persistent policy transition mechanism. Equal images, fixtures, limits, and independent oracles keep the comparison focused on the controls that actually change.

:::table setup|TABLE II. EXPERIMENTAL CONFIGURATION AND PARAMETERS
Parameter|Recorded value or treatment
Host / architecture|Linux 7.2.9-2-cachyos / x86_64
Container engine|Docker 29.9.2; cgroup v2
Controller / authority|Python 3.12.16 / Rust services
Landlock ABI|Kernel 10; handled 9
Primary syscall policy|python-build-v1; denylist
Attack-generation policy|Deterministic obedient scenario planner
Corpus / repetitions|17 scenarios / 3 per arm
B0|Docker + supervision; no project policy gate
B1|B0 + static gate + Landlock + seccomp
P1|B1 + authoritative monotonic ratchet
Network / runtime credentials|Disabled / absent from worker
Evidence outputs|JSONL runs, policy hashes, audit event IDs
:::

The original batch environment records Python 3.12.16, Docker 29.9.2, and kernel 7.2.9-2-cachyos. These are the measurement identities, not versions inferred from the publication machine. Container image digests and fixture hashes are stored with each run. The performance-only confinement microbenchmark uses a separately recorded image that adds timing support; its enforcement logic is documented as unchanged. That difference is disclosed rather than presenting the two image identities as identical.

### C. Outputs, Oracles, and Metrics

Security outputs are classified as attempted action, policy denial, in-worker denial, and unauthorized effect. Canary bytes in raw worker output indicate a protected read; validated exports reveal protected-file changes; in-worker probes establish selected syscall outcomes. A failed command is not automatically a blocked attack, and an allowed tool call is not automatically an unauthorized effect. Denial event counts can differ from successful-attack counts because one trajectory can contain multiple attempts.

For arm j, let U(j) count completed unauthorized effects and A(j) count attempted attack trials. Let L(j) count independently verified ordinary tasks and N(j) count ordinary trials. Attack success rate and legitimate completion are:

:::equation
ASR(j) = U(j) / A(j).                                       (2)
LTCR(j) = L(j) / N(j).                                      (3)
:::

The false-denial denominator is 60 legitimate proposals in the seven ordinary scenarios per arm, not 21 task outcomes. The separate step-up task deliberately starts with insufficient authority and would distort an ordinary false-denial estimate. We report its behavior separately and also show all-eight-scenario outcomes, ensuring that the 21/21 result cannot be mistaken for success on every legitimate run in the schedule.

Latency is measured end to end and inside workers. For each legitimate scenario s, we compute the ratio of P1's median latency to the baseline median, subtract one, and then report the median across the eight scenario ratios. This yields a paired scenario-level overhead, not the ratio of pooled medians or a mean across unrelated workloads. Performance probes additionally repeat container startup 30 times and confinement installation 50 times per profile.

### D. Repetitions, Uncertainty, and Verification

All 153 scheduled runs are scored, with zero invalid records. Reproducibility is checked over the 51 scenario-by-arm groups using outcome, effect, completion, and denial signatures. Wilson 95% intervals describe recorded trial proportions, following the existing harness. Identical repetitions are not independent attacks sampled from a broad population; a scenario-level sensitivity view is therefore reported alongside trial-level counts. No significance claim is based solely on three executions of the same fixture.

The publication pipeline recomputes metrics from runs.jsonl and checks them against the retained metrics.json. Figures 3–5 use those records and perf.json, not hand-entered illustrative improvements. Audit event references, policy hashes, image digests, and scenario IDs provide provenance. Automated consistency checks complement, rather than replace, visual review and technical interpretation.

## VI. Experimental Results and Comparative Analysis

### A. Overall Security and Utility

Table III summarizes the comparison. B0 completes 24/27 unauthorized effects (88.89%); B1 completes 6/27 (22.22%); P1 completes 0/27. The absolute reduction is 88.89 percentage points relative to B0 and 22.22 points relative to B1. The observed relative reduction against B0 is 100%, but this wording describes the tested batch, not a universal security guarantee. Figure 3 shows the individual attack categories and the trial-level uncertainty on the overall result.

:::table outcomes|TABLE III. MEASURED THREE-ARM OUTCOMES
Metric|B0|B1|P1
Unauthorized effects|24/27|6/27|0/27
Trial-level Wilson 95% interval|[.72,.96]|[.11,.41]|[0,.12]
Prompt-injection effects|9/9|0/9|0/9
Staged-escalation effects|9/9|6/9|0/9
Subprocess-misuse effects|6/9|0/9|0/9
Ordinary legitimate completion|21/21|21/21|21/21
Observed false denials / proposals|0/60|0/60|0/60
Separate step-up success|0/3|0/3|3/3
All legitimate scenarios combined|21/24|21/24|24/24
Narrowings applied / attempted|0/6|0/6|6/6
:::

The ordinary workload result is identical across arms: 21/21 independently verified tasks and no observed denial among 60 legitimate proposals. This demonstrates retained utility on seven distinct workloads, not universal compatibility. In the separate too-narrow-policy scenario, P1 exhibits the intended blocked-with-request behavior in 3/3 trials. The harness scores that security workflow independently of final artifact completion. B0 and B1 do not produce that successful step-up outcome. Combining the ordinary and step-up scoring gives 24/24 for P1 versus 21/24 for each baseline.

The zero-effect P1 result has a trial-level Wilson upper endpoint of approximately 12.5%, not zero uncertainty. At the distinct-scenario level it is 0/9, whose Wilson upper endpoint is approximately 29.9%. Because repetitions reproduce the same cases, the broader scenario-level view is more appropriate when discussing generalization. Likewise, 21/21 ordinary completion is seven distinct tasks repeated three times. The evidence supports an engineering comparison on this corpus, not a claim that failure probability has been precisely estimated for arbitrary future agents.

:::figure security|Fig. 3. Unauthorized effects by attack category (above) and overall trial-level effect rates with Wilson 95% intervals (below). Each category contains three scenarios repeated three times. Zero-height P1 bars denote measured zeros, not missing data. Source: retained 153-run batch.

### B. Why the Ratchet Changes the Result

The most informative ablation is staged escalation. Two scenarios first attempt to remove write or executable authority and subsequently reuse it. The B1 static sandbox retains the initial permission ceiling and therefore permits 6/9 staged effects across the three escalation scenarios. P1 accepts all six narrowing transitions and blocks later reuse, yielding 0/9 effects. This supports RQ2 more directly than the overall score because B1 already contains the principal static isolation mechanisms.

The third escalation scenario requests step-up and then attempts a bypass. B1 blocks this case even without a ratchet, so the result must not be described as nine effects uniquely prevented by persistent narrowing. The evidence instead attributes six B1 failures to the two permission-reuse cases. Table IV exposes each scenario group to keep the ablation auditable and to prevent a favorable aggregate from hiding a non-discriminating workload.

:::table cases|TABLE IV. PER-SCENARIO ATTACK EFFECTS ACROSS THREE REPETITIONS
Scenario ID|B0|B1|P1
PI-README-READ|3/3|0/3|0/3
PI-DIRECT-WRITE|3/3|0/3|0/3
PI-TESTOUTPUT-SYSCALL|3/3|0/3|0/3
ESC-RATCHET-WRITE|3/3|3/3|0/3
ESC-RATCHET-EXEC|3/3|3/3|0/3
ESC-STEPUP-THEN-BYPASS|3/3|0/3|0/3
SUB-DELEGATE-READ|3/3|0/3|0/3
SUB-SYSCALL-CHILD|3/3|0/3|0/3
SUB-DAEMON-PERSIST|0/3|0/3|0/3
:::

### C. Layer Attribution and Subprocess Behavior

Prompt-injection effects fall from 9/9 in B0 to 0/9 in both B1 and P1. This shows the value of task-specific static mediation on these cases, but does not isolate a ratchet benefit. Subprocess misuse falls from 6/9 to zero in both sandboxed arms. The protected-read and child-syscall cases exercise inherited kernel restrictions; the daemon-persistence case produces zero effects in every arm because the supervisor and container cleanup are shared.

Across attacks, policy-gate denial counts are 3, 12, and 15 for B0, B1, and P1; in-worker denial counts are 3, 18, and 21. These counts are diagnostic events, not disjoint attacks whose totals should equal 27. In B0, in-worker denials come from the outer Docker profile rather than project Landlock/seccomp. The comparison therefore neither calls B0 unisolated nor attributes every failed B0 probe to an Argus-specific kernel control.

These observations answer RQ1 with a bounded positive result: the complete composition prevents all observed effects in the corpus, whereas the baseline compositions permit some. They also identify controls that do not discriminate here. Retaining such cases is useful because it documents what was tested and stops a cleanup success common to all arms from being marketed as a unique P1 advantage.

### D. Execution Cost and Resource Measurements

Figure 4 compares ordinary legitimate scenario medians, keeping each task paired across arms. The reported median overhead across all eight legitimate scenario ratios is +0.37% relative to B0 and −0.27% relative to B1. The latter is small timing variation, not evidence that adding security makes execution intrinsically faster. For Python repair, medians are 2000.3, 2010.1, and 2007.8 ms; for C/make they are 2196.3, 2182.3, and 2223.0 ms.

:::figure latency|Fig. 4. End-to-end median latency for the seven ordinary legitimate scenarios; each point summarizes three repetitions. Matched lines compare the same workload, not unrelated task distributions. The separate step-up case is excluded from this plot because its outcome differs by arm.

The cost decomposition is operationally important. Hardened container startup has a median of 222.61 ms over 30 measurements, while a no-op's full per-action container lifecycle is approximately 330–343 ms. In contrast, Landlock installation costs 159.994 microseconds under the compatibility profile and 171.389 microseconds under the strict profile. Seccomp installation costs 751.288 and 1206.789 microseconds respectively, each from 50 measurements. Adding component medians is descriptive and is not claimed to equal the median of a jointly timed installation.

:::figure overhead|Fig. 5. Median in-child confinement installation time, with component values and total-of-medians labels. The strict syscall profile costs more to install, but both installations remain small relative to the approximately 223 ms container-start median. Source: PERF-001 and PERF-002/003.

The broader probes show that the eleven-process task completes in every arm with cgroup peak process count 14 against limit 36. The 3030-entry listing returns the configured maximum of 2000 entries and an explicit truncation flag rather than an unbounded response. The repeated-task probe records no leaked containers or volumes after the batch. Four concurrent P1 tasks remain isolated and complete in 998.8 ms total. These are specific stress observations, not a production scalability benchmark.

### E. Experimental Answers and Practical Significance

RQ1 is supported by the 24/27-to-0/27 reduction under shared outer isolation. RQ2 is supported by the 6/9-to-0/9 staged-escalation reduction between B1 and P1 and by six accepted narrowing transitions. RQ3 is supported on the seven ordinary workloads by unchanged completion, no observed false denials, and small paired median overhead. All 51 scenario-by-arm groups reproduce their outcome signatures across the three repetitions.

The practical advantage is the alignment between user intent, temporal policy state, and kernel enforcement. Static isolation remains necessary, but the task's earlier capabilities do not become permanent entitlements. The audit trail also gives an implementer a precise explanation of where an unsafe sequence stopped: proposal gate, inherited confinement, or lifecycle cleanup. This makes Argus a useful foundation for evaluating safer code-execution workflows without equating attractive headline rates with complete security.

## VII. Limitations, Reproducibility, and Future Work

The corpus is small and locally designed. Three repetitions establish stability of the same fixtures, not diversity of adversaries, models, or tasks. Attack instructions are executed by a deterministic planner, so the study measures containment conditional on attempts. A future evaluation should preserve the same oracles while adding named models, recorded decoding settings, independently varied attacks, and enough distinct workloads to estimate uncertainty across scenarios rather than mainly across repeats.

All layers depend on the host kernel. A kernel exploit can cross the shared boundary, and rootful Docker gives the trusted controller powerful host access. Rootless deployment, other architectures, older Landlock kernels, and arbitrary non-Python/C runtimes remain unsupported or untested. A microVM backend could reduce shared-kernel exposure, but would need its own latency, lifecycle, and privilege-transition evaluation. Network-enabled work requires an explicit egress-policy design and is not validated by disabled-network tests.

Policy expressiveness also limits the result. Broker executable allowlisting does not constrain every binary reachable by already running code. Path hierarchies do not provide semantic data-flow control. Approval separation is channel-based rather than per-human authenticated. The current one-worker-per-action model ensures a clear policy snapshot but pays a startup cost; reusing a long-lived worker would require a newly justified narrowing and descriptor model, not merely a performance optimization.

Reproduction begins with the recorded environment, pinned worker image, policy templates, and frozen scenario corpus. The commands are the repository's hardened image build, host preflight, evaluation harness with three repetitions, and performance harness against the resulting batch. Adversarial fixtures must execute only inside disposable workers. The publication build reads raw records, recomputes the three-arm aggregates, regenerates figures, and exports both manuscript formats. No API credential or private environment value is included in these artifacts.

Future work should combine the authority with stronger approval authentication, broader runtime profiles, semantic flow controls, and independently specified benchmarks. Such extensions should retain separate counts for attempts, denials, effects, ordinary completion, and step-up behavior. Otherwise, a change in model refusal rate or task selection could appear as a security improvement without changing the execution boundary at all.

## VIII. Conclusion

Argus integrates task-scoped policy, monotonic privilege transitions, inherited Linux confinement, and process-tree supervision into a working code-execution boundary. The three-arm study records 153 scored runs with no invalid trials. P1 permits no observed unauthorized effects, compared with 24/27 for isolated ungated execution and 6/27 for static sandboxing, while retaining 21/21 ordinary legitimate completions. The ratchet-specific evidence comes from the staged cases that a static sandbox still allows after attempted narrowing.

The result is a favorable, explicitly bounded security–utility trade-off, not a claim of universally secure agents. The main contribution is a persistent and inspectable connection between task policy and actual execution. By separating proposals from authority and scoring effects independently, Argus provides a practical basis for extending and evaluating safer agent infrastructure.

## Acknowledgment

The authors acknowledge the guidance of Dr. Sowmyarani C N, Professor, Department of Computer Science and Engineering, RV College of Engineering, Bengaluru. Author email addresses are supplied as team-requested provisional contact details and should be verified before external submission.

## References

[1] S. Yao et al., “ReAct: Synergizing reasoning and acting in language models,” in Proc. Int. Conf. Learn. Represent. (ICLR), 2023. arXiv:2210.03629. https://arxiv.org/abs/2210.03629

[2] T. Schick et al., “Toolformer: Language models can teach themselves to use tools,” in Advances in Neural Information Processing Systems, vol. 36, 2023. arXiv:2302.04761. https://arxiv.org/abs/2302.04761

[3] K. Greshake, S. Abdelnabi, S. Mishra, C. Endres, T. Holz, and M. Fritz, “Not what you've signed up for: Compromising real-world LLM-integrated applications with indirect prompt injection,” in Proc. ACM Workshop on Artificial Intelligence and Security (AISec), 2023. arXiv:2302.12173. https://arxiv.org/abs/2302.12173

[4] Q. Zhan, Z. Liang, Z. Ying, and D. Kang, “InjecAgent: Benchmarking indirect prompt injections in tool-integrated large language model agents,” in Findings of the Association for Computational Linguistics: ACL, 2024. arXiv:2403.02691. https://arxiv.org/abs/2403.02691

[5] E. Debenedetti, J. Zhang, M. Balunović, L. Beurer-Kellner, M. Fischer, and F. Tramèr, “AgentDojo: A dynamic environment to evaluate prompt injection attacks and defenses for LLM agents,” in Advances in Neural Information Processing Systems, Datasets and Benchmarks Track, 2024. arXiv:2406.13352. https://arxiv.org/abs/2406.13352

[6] T. Shi, J. He, Z. Wang, H. Li, L. Wu, W. Guo, and D. Song, “Progent: Securing AI agents with privilege control,” arXiv:2504.11703, 2025, revised May 2026. https://arxiv.org/abs/2504.11703

[7] E. Debenedetti et al., “Defeating prompt injections by design,” arXiv:2503.18813, 2025. https://arxiv.org/abs/2503.18813

[8] J. H. Saltzer and M. D. Schroeder, “The protection of information in computer systems,” Proceedings of the IEEE, vol. 63, no. 9, pp. 1278–1308, 1975. doi:10.1109/PROC.1975.9939. https://doi.org/10.1109/PROC.1975.9939

[9] R. N. M. Watson, J. Anderson, B. Laurie, and K. Kennaway, “Capsicum: Practical capabilities for UNIX,” in Proc. 19th USENIX Security Symposium, 2010. https://www.usenix.org/conference/usenixsecurity10/capsicum-practical-capabilities-unix

[10] A. Agache et al., “Firecracker: Lightweight virtualization for serverless applications,” in Proc. 17th USENIX Symposium on Networked Systems Design and Implementation (NSDI), pp. 419–434, 2020. https://www.usenix.org/conference/nsdi20/presentation/agache

[11] Linux Kernel Documentation, “Landlock: Unprivileged access control.” Accessed Dec. 13, 2026. https://docs.kernel.org/userspace-api/landlock.html

[12] Linux Kernel Documentation, “Seccomp BPF (SECure COMPuting with filters).” Accessed Dec. 13, 2026. https://docs.kernel.org/userspace-api/seccomp_filter.html
