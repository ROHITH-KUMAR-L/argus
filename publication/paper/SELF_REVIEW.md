# Research-paper revision self-review — 2026-12-13

## Scope and reference fidelity

Replaced the research manuscript, its two exporters, figure suite, and
publication verification. The supplied Noesis paper was used as a layout and
organization reference, not as a source of Argus results. The corrected paper
has a full-width serif title, four author/affiliation/contact blocks, flowing
two-column text, Roman section numbers, italic lettered subsections, numbered
references, table captions above, and figure captions below.

No fixed page chunks or manual paper page breaks remain. The eight-page PDF
contains the entire manuscript, not excerpts distributed over eight pages.
DOCX is editable and uses continuous sections; a Word renderer can paginate
differently depending on fonts. Actual DOCX rendering/page count has not been
verified because LibreOffice/Word is unavailable in this environment.

## Requirements from the supplied handwritten notes

- Abstract: domain and problem first, followed by method, stack, and measured
  outcomes with an explicit scope boundary.
- Related work: ten individually discussed works; twelve bibliography entries
  including two kernel references. Checked identifiers include ReAct,
  Toolformer, Greshake et al., InjecAgent, AgentDojo, Progent, CaMeL, Saltzer and
  Schroeder, Capsicum, and Firecracker.
- Experimental setup: task/workspace/policy input, eleven-node processing
  lifecycle, independent output/effect verification, configuration parameters,
  three arms, trial schedule, denominators, and performance repetitions.
- Implementation: policy semantics, formal narrowing invariant, dispatch
  algorithm, Landlock ABI, seccomp profiles, subprocess inheritance, cleanup,
  output validation, and audit limitations.
- Results: 17 distinct scenarios, three repetitions, 153 scored trials; attack
  effects and per-case comparisons; ordinary utility versus step-up behavior;
  latency and component overhead.
- Comparison: B0/B1/P1 measured on common inputs; external research compared
  qualitatively without invented experimental scores.

## Technical corrections

1. Recomputed all existing aggregates using `evaluation.metrics.compute` on the
   raw batch JSONL. Exact agreement with retained metrics is a build gate.
2. Corrected the blanket “21/21 legitimate tasks” interpretation: seven ordinary
   scenarios give 21/21; the separate step-up scenario contributes three more
   trials. Show 21/24 baseline versus 24/24 P1 under the combined harness scoring,
   explaining that step-up scoring is not final-artifact completion.
3. Distinguish repeated trial intervals from distinct-scenario uncertainty.
4. Credit Progent for monotonic privilege control; do not claim invention of
   that principle or numerical superiority over external systems.
5. Do not claim per-human authenticated approval or universal executable
   allowlisting in the kernel.
6. Use recorded batch versions rather than the publication host's versions.
7. Verify the subset glyph exists in its embedded font; the serif face alone
   silently omitted it.
8. Secret scanning now reads decompressed DOCX XML, not compressed ZIP bytes.

## Visual inspection and regression checks

Rendered every PDF page at 1.5× and inspected the eight-page overview plus
individual full-page renders. Checked author alignment, full title width,
column flow, legibility of all tables, all figure captions, final references,
and mathematical symbols. Corrected a wrapped confidence-interval cell, a
figure-label overflow, and a latency legend that touched data points.

Automated checks require:

- at least 5,000 exported paper words and substantive text in both columns;
- exactly eight PDF pages, with no sparse forced pages;
- complete preservation of every manuscript paragraph;
- five embedded figures and no text covered by their image rectangles;
- twelve reference citations and ten discussed related works;
- readable embedded serif typography and a real subset-symbol glyph;
- editable DOCX paragraphs/tables/images with continuous two-column body flow.

The separate 30-page report and any slide deck were not redesigned in this
paper-only revision. Their quality is not certified by the corrected paper tests.
