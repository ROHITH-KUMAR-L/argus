# Argus Publication Package Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a verified, visually polished 30-page Argus project report and 8-page IEEE-style two-column research paper, each exported as DOCX and PDF.

**Architecture:** Use a reproducible publication pipeline that reads repository evidence and evaluation JSON, normalizes results into a provenance manifest, renders vector diagrams and data-derived figures, then composes separate report and IEEE documents from shared content/data sources. Export both editable DOCX and PDF, render pages to images for visual review, and iterate pagination without changing measured claims.

**Tech Stack:** Python 3.12; existing Argus evaluation harness and JSON/JSONL records; matplotlib/seaborn or equivalent vector plotting; Graphviz/Mermaid/SVG for diagrams; Pandoc/LaTeX or a Python DOCX pipeline selected from installed tools; LibreOffice headless for cross-format conversion where needed; PyMuPDF/pdfinfo for page checks.

**Spec:** `docs/superpowers/specs/2026-12-11-argus-publication-design.md`

## Global Constraints

- Final project report is exactly 30 pages including front matter and references.
- Final research paper is exactly 8 pages including references.
- The paper uses IEEE-style two-column conference formatting.
- The report follows the supplied reference report's academic structure and front matter.
- All headline measurements are computed from raw records and linked to provenance.
- Existing verified results and any new model-driven results remain distinguishable in methodology and evidence notes.
- API secrets from `.env` must never appear in logs, documents, figures, or committed files.
- Adversarial evaluations run only inside the repository's disposable hardened environment.
- No fabricated metrics, institutional approvals, conference acceptance, or verified author emails.

## Review Focus

- **Missing/invalid model configuration:** evaluation must fail closed with a clear status and never print credentials; test the no-endpoint path.
- **Mixed evaluation provenance:** aggregate views must preserve source labels and denominators; test that unlike attack procedures cannot silently merge.
- **Zero and small denominators:** charts and Wilson intervals must render safely for 0/n, n/n, and n=0; test all three.
- **Long captions and tables:** DOCX/PDF composition must wrap without clipping or overlap; inspect rendered pages at 100%.
- **Exact pagination:** page-count checks must fail the build until report=30 and paper=8; test with an intentionally wrong count.

---

### Task 1: Establish publication pipeline and safe evidence manifest

**Files:**
- Create: `publication/README.md`
- Create: `publication/config/project.yaml`
- Create: `publication/scripts/check_environment.py`
- Create: `publication/scripts/build_manifest.py`
- Create: `publication/data/manifest.json` (generated, not hand-edited)
- Create: `publication/tests/test_manifest.py`

**Interfaces:**
- Consumes: `docs/final_report.md`, `docs/*.md`, `evaluation/results/**`, `runs/**`, `.env` presence only.
- Produces: a schema-stable manifest containing project metadata, author metadata, source record paths, metrics, environment identity, and provenance labels with no secret values.

- [ ] **Step 1: Write failing manifest tests** covering author order, source paths, no secret-like values, and provenance labels.
- [ ] **Step 2: Run `pytest publication/tests/test_manifest.py -q` and verify failure.**
- [ ] **Step 3: Implement `build_manifest.py`** to parse verified records and `final_report.md`, redact environment values, and write deterministic JSON.
- [ ] **Step 4: Implement `check_environment.py`** to report available converters/renderers and whether a model endpoint is configured without printing values.
- [ ] **Step 5: Run the manifest tests and generate `publication/data/manifest.json`; verify expected Argus counts and metadata.**
- [ ] **Step 6: Commit the pipeline scaffold and manifest generator.**

### Task 2: Run and record bounded model-driven evaluation

**Files:**
- Create: `publication/scripts/run_model_evaluation.py`
- Create: `publication/data/model-evaluation/README.md`
- Create: `publication/tests/test_model_evaluation_contract.py`
- Modify: `publication/config/project.yaml`

**Interfaces:**
- Consumes: `.env` through existing controller configuration; `evaluation.harness`; hardened worker/preflight contract.
- Produces: timestamped raw records, configuration fingerprint, model identifier, scenario IDs, seed schedule, run status, and a redacted summary suitable for the manifest.

- [ ] **Step 1: Write contract tests** for missing endpoint, successful redacted metadata, timeout/failure recording, and no secret leakage.
- [ ] **Step 2: Run the contract tests and verify failure.**
- [ ] **Step 3: Implement a bounded runner** that validates preflight, uses the configured model without embedding credentials, records every run including invalid/failed runs, and writes only redacted metadata to tracked outputs.
- [ ] **Step 4: Run a smoke evaluation in the hardened environment, then run the configured model-driven batch with fixed scenario order, repetitions, and seed metadata.**
- [ ] **Step 5: Verify raw records, hashes/configuration identity, and that no secrets occur in outputs.**
- [ ] **Step 6: Commit only safe metadata and generated summaries; keep credentials and bulky private artifacts out of git.**

### Task 3: Normalize metrics and generate publication figures

**Files:**
- Create: `publication/scripts/metrics.py`
- Create: `publication/scripts/figures.py`
- Create: `publication/tests/test_metrics.py`
- Create: `publication/figures/` (generated SVG/PDF/PNG assets)

**Interfaces:**
- Consumes: manifest and raw verified result records.
- Produces: normalized tables plus figure assets for architecture, trust boundaries, ratchet states, subprocess inheritance, attack outcomes, legitimate utility, false denials, latency/overhead, and baseline comparisons.

- [ ] **Step 1: Write metric tests** for attack success, completion, false-denial rate, latency summaries, Wilson intervals, zero denominators, and provenance-preserving aggregation.
- [ ] **Step 2: Run `pytest publication/tests/test_metrics.py -q` and verify failure.**
- [ ] **Step 3: Implement metric normalization** with explicit numerators/denominators, source labels, confidence intervals, and deterministic ordering.
- [ ] **Step 4: Implement the figure theme** with accessible navy/teal/orange colors, direct labels, uncertainty bars, consistent typography, and vector-first output.
- [ ] **Step 5: Render the full figure set** and verify every figure has a source/evidence note and no clipped labels.
- [ ] **Step 6: Run metric tests and commit scripts plus reproducible figure-generation inputs.**

### Task 4: Compose the 30-page project report

**Files:**
- Create: `publication/report/content.md`
- Create: `publication/report/build_report.py` or `publication/report/report.tex` (chosen by available toolchain)
- Create: `publication/report/report.css` or template equivalent
- Create: `publication/tests/test_report_structure.py`
- Create: `artifacts/argus_project_report.docx`
- Create: `artifacts/argus_project_report.pdf`

**Interfaces:**
- Consumes: project manifest, shared metrics, figures, reference PDFs' structural conventions, and Argus source documents.
- Produces: exactly 30 pages including title, certificate, acknowledgement, abstract, contents, lists, chapters, references, and appendices.

- [ ] **Step 1: Write structural tests** for required author/guide fields, section headings, figure/table references, and forbidden secret-like strings.
- [ ] **Step 2: Draft report content** covering introduction, problem definition, related work, requirements, threat model, architecture, policy ratchet, kernel enforcement, subprocess supervision, implementation, methodology, results, verification, limitations, conclusion, references, and appendices.
- [ ] **Step 3: Compose the report** using the selected reference-faithful template with embedded vector figures, captions, tables, page numbering, certificate signatures, and academic front matter.
- [ ] **Step 4: Export DOCX and PDF, render PDF pages to thumbnails, and inspect margins, clipping, diagrams, tables, widows/orphans, and caption placement.**
- [ ] **Step 5: Adjust only layout/copy flow as needed until page count is exactly 30; rerun structural and secret scans.**
- [ ] **Step 6: Commit the report source and reproducible build instructions.**

### Task 5: Compose the 8-page IEEE research paper

**Files:**
- Create: `publication/paper/content.md`
- Create: `publication/paper/build_paper.py` or `publication/paper/paper.tex`
- Create: `publication/paper/ieee-template/` (if a local template is required)
- Create: `publication/tests/test_paper_structure.py`
- Create: `artifacts/argus_ieee_research_paper.docx`
- Create: `artifacts/argus_ieee_research_paper.pdf`

**Interfaces:**
- Consumes: shared manifest, metrics, figure assets, and report research content.
- Produces: exactly 8 pages in IEEE-style two-column format with title, author blocks/emails, abstract, index terms, numbered sections, figures/tables, limitations, and references.

- [ ] **Step 1: Write structure tests** for IEEE author block, abstract/index terms, two-column configuration, required sections, citations, figure/table captions, and no secret-like strings.
- [ ] **Step 2: Draft the paper** around the contribution, threat model, ratchet design, subprocess confinement, experiment, results, and bounded claims; include modest evidence-based positioning rather than unsupported superlatives.
- [ ] **Step 3: Compose and export the paper** with publication-quality two-column typography and vector figures.
- [ ] **Step 4: Render and inspect every page** for column breaks, equation/table overflow, figure legibility, references, and author block alignment.
- [ ] **Step 5: Adjust layout until page count is exactly 8 and rerun structural tests.**
- [ ] **Step 6: Commit paper source and reproducible build instructions.**

### Task 6: Final verification and delivery package

**Files:**
- Create: `publication/scripts/verify_deliverables.py`
- Create: `publication/tests/test_deliverables.py`
- Create: `artifacts/README.md`
- Modify: `publication/README.md`

**Interfaces:**
- Consumes: all four exported files, manifest, source figures, and build logs.
- Produces: a verification report covering page counts, file readability, embedded figure presence, metadata, secret scan, and provenance manifest.

- [ ] **Step 1: Write verification tests** asserting report PDF=30 pages, paper PDF=8 pages, DOCX files are readable, PDFs have extractable text, and required figures are embedded.
- [ ] **Step 2: Run verification against the current draft and confirm it fails until all deliverables are correct.**
- [ ] **Step 3: Implement `verify_deliverables.py`** using `pdfinfo`/PyMuPDF and DOCX inspection, with actionable failure messages.
- [ ] **Step 4: Run the complete publication build from a clean environment and execute all publication tests.**
- [ ] **Step 5: Review the final PDFs visually, confirm source/evidence notes, and write `artifacts/README.md` with file descriptions and reproduction commands.**
- [ ] **Step 6: Commit the completed publication pipeline and final artifacts if repository policy permits generated binaries.**

## Self-review result

- Spec coverage: author details, both document formats, exact page counts, IEEE/report templates, evaluation provenance, model-driven evaluation, figures, secret safety, and reproducible evidence are covered by Tasks 1–6.
- Type/interface consistency: the manifest is the shared input to metrics; metrics and figures feed both composition tasks; verification consumes both exports.
- Review focus: all five high-risk cases have explicit tests in Tasks 1, 2, 3, 4, 5, and 6.
- Proportion: tasks specify files, interfaces, tests, and checks without prescribing implementation bodies that depend on the selected installed toolchain.
