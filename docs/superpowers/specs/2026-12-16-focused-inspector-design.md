# Focused Inspector — approved execution layout

The user chose option 3, `.impeccable/prototypes/execution-layouts/inspector.html`,
after rejecting tiny action-summary text and the large empty setup column.
Implement directly on main, preserving the landing and publication branch.

## Contract

- Separate Task setup and Run evidence views. Starting/selecting a run opens
  evidence; switching views preserves the draft, run and selected action.
- Evidence has an outcome, captured prompt, an action selector and a large
  detail pane. Group related proposal, authorization and worker records, but
  never infer authorization or worker success from absent events.
- Use action IDs when present. Proposals currently precede assigned IDs; bind
  only the matching immediately pending proposal to its subsequent decision.
  Unmatched events stay visible, not silently assigned to another action.
- Raw audit events, approvals, run metadata, artifacts and history remain
  available. Distinguish authority denials, kernel denials, worker failures,
  independent checks and unverified custom-task outcomes.
- Actual execution prose/inputs: 18px; metadata, timestamps, code and secondary
  labels: at least 16px. Action headings 22–30px. Use the approved local Geist,
  white/graphite/slate palette. Test computed text sizes in the rendered UI.
- At narrow widths stack the action list and inspector; selecting an action
  brings the detail pane into view without hiding it under the navbar.
- Keyboard interaction, selected states, empty/loading/error states and long
  paths/output must remain readable. No hidden reasoning, synthetic telemetry
  or prototype run controls ship.

The chosen approach trades simultaneous setup/evidence visibility for larger
reading surfaces. Alternatives were the wide workbench and control rail.
