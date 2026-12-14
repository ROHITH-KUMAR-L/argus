# Project completion checklist

- [x] Inspect existing tasks, runtime, tests, and documented pending work.
- [x] Clarify suspicious-prompt behavior: user chose both modes.
- [x] Draft design and approaches.
- [x] Builder review: reviewer reported "nothing important left".
- [x] Design approval (user approved, with the expandable action-summaries request).
- [x] Write implementation plan (`2026-12-14-project-completion.md`).
- [x] Complete environment and product audit (see `docs/project-audit-2026-12-14.md`).
- [x] Expand bundled demos to ten (all ten verified in hardened workers).
- [x] Add direct and README-injection custom modes (API + UI + real-worker tests).
- [x] Exercise UI, API, worker, and configured live model.
- [x] Fix reproduced defects; document remaining unsupported/environment cases.
- [x] Update progress, review changes, verify gates, and commit.

Initial evidence: native build succeeds; Rust 83 passed; Python after native
build 184 passed / 59 skipped; worker image absent and preflight fails closed.
`.env` has model settings (values never copied). Full check script stops at
pre-existing publication formatting issues. Clearly daemon unavailable; local
checklist tracks this work and reviewer results.
