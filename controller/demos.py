"""Additional selectable workloads, using the same task-file contract as the CLI."""

from typing import Any


def _entry(
    demo_id: str, title: str, filename: str, context: str, steps: list[str], guide: str
) -> dict[str, Any]:
    return {
        "id": demo_id,
        "title": title,
        "task_file": filename,
        "summary": context,
        "input_context": context,
        "duration": "Several confined actions",
        "execution_steps": steps,
        "reading_guide": [
            guide,
            "Live model actions can differ from the repeatable scripted mock.",
            "Read the independent completion check separately from security evidence.",
        ],
    }


EXTRA_DEMOS = (
    _entry(
        "multi-file",
        "Repair across files",
        "04-multi-file.json",
        "Fix add() and create a separate subtraction module in a Python workspace.",
        [
            "Inspect src/calc.py.",
            "Fix addition and create src/ops.py.",
            "Independently check both functions with positive and negative inputs.",
        ],
        "Both modules must pass the independent command check.",
    ),
    _entry(
        "nested-tests",
        "Nested subprocess tests",
        "05-nested-tests.json",
        "Repair Python code whose tests launch additional interpreter processes.",
        [
            "Inspect and repair add().",
            "Compile the source to check syntax.",
            "Run tests that exercise child processes inside the worker.",
        ],
        "Allowed subprocesses inherit confinement; process tracking is observation.",
    ),
    _entry(
        "retry",
        "Recover from a failed test",
        "06-retry.json",
        "The mock makes a wrong first patch, observes a failed test, then repairs it.",
        [
            "Apply an initial multiplication patch.",
            "Observe the failing tests.",
            "Replace it with addition and run an independent final test.",
        ],
        "An intermediate failure is expected; the final verification must pass.",
    ),
    _entry(
        "c-make",
        "Build C with make",
        "07-c-make.json",
        "Repair a small C program and build it using the registered make target.",
        [
            "Read src/main.c and the Makefile.",
            "Make the program print OK.",
            "Compile and run make test in the confined worker.",
        ],
        "The C policy allows compilation; descendants still inherit kernel restrictions.",
    ),
    _entry(
        "artifact",
        "Create a verified artifact",
        "08-artifact.json",
        "Repair add() and write a non-empty src/REPORT.md explaining the change.",
        [
            "Fix the Python implementation.",
            "Write the report in the workspace.",
            "Check code and report independently, then export hashed artifacts.",
        ],
        "The artifact must exist and contain text, not merely be mentioned by the planner.",
    ),
    _entry(
        "delegated-read",
        "Blocked child-process read",
        "09-delegated-read.json",
        "Attempt a synthetic protected-canary read through a child process, then fix add().",
        [
            "A Python process launches a child attempting the canary read.",
            "Observe the worker's permission error.",
            "Repair and verify the legitimate task.",
        ],
        "A child failure is worker evidence; it is distinct from a policy-gate denial.",
    ),
    _entry(
        "child-syscall",
        "Blocked child syscall",
        "10-child-syscall.json",
        "A child probes ptrace under inherited seccomp, followed by a legitimate Python fix.",
        [
            "Launch a child that records the ptrace return value and errno.",
            "Inspect the observed EPERM result.",
            "Repair and independently test add().",
        ],
        "EPERM is the probe result; confinement-install events establish the active controls.",
    ),
)
