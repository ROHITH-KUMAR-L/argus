# Research-paper correction — 2026-12-13

## Root cause
The previous generator distributed approximately 1,200 words across eight forced
pages. It used absolute figure positions, repeated title data, omitted substantive
related work and configuration detail, and could discard overflowing lines.
Tests checked counts rather than coverage, legibility, or research substance.

## Correction checklist
- [x] Replace fixed chunks with automatic, two-column IEEE-style text flow.
- [x] Write an original, substantial manuscript with ten individually discussed
  related works and checked bibliographic identities.
- [x] Explain inputs, processing, outputs, policy semantics, algorithm,
  implementation parameters, trial counts, independent oracles, and comparisons.
- [x] Recompute quantitative results from raw records; explain the step-up
  exclusion and repeated-scenario dependence explicitly.
- [x] Generate print-readable architecture, ratchet, comparison, and performance
  graphics with captioned data sources.
- [x] Produce editable DOCX and an eight-page PDF from shared manuscript content.
- [x] Test content preservation, author block, references, chart embedding,
  readable type, page density, and source-data consistency.
- [x] Render and inspect all eight PDF pages; record the self-review.
- [x] Commit the correction on the existing publication branch.

## Scope
Replace the research paper, its figures, builder, tests, and publication notes.
The report and any presentation are not silently declared corrected by this
paper-only revision. Do not fabricate new experiments or claim live-model results.
