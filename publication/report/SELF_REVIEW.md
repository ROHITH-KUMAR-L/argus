# Project report correction — self-review

## Reference fidelity
The supplied Noesis report was inspected for physical page size, font identities,
type sizes, text positions, and front-matter order. The rebuilt report uses A4,
Liberation Serif 12 pt body text, 16 pt chapter headings, 13 pt subheadings,
reference-like binding margins, a running title, and centered footer numbering.
Cover and certificate are unnumbered; acknowledgements through lists use Roman
numbers; main text restarts at 1.

The report has the reference's cover, certificate with blank signature fields,
acknowledgement, abstract, contents, combined figure/table lists, numbered
chapters, references, and artifact appendix. The institution, four author USNs,
guide, project name, and Experiential Learning 2026–27 details are retained.
No unrelated course/faculty identity is copied from the example.

## Substantive replacement
Removed the original modulo-based page selection, repeated filler paragraph,
29 forced page breaks, and generic figure captions. The new report contains
approximately 9,100 source words, eight embedded figures, ten numbered tables,
implementation and protocol detail, explicit trial counts, measured results,
limitations, and twelve references.

Verified research text is included from explicit sections of the corrected
paper source and expanded with report-specific engineering detail. Its first
PDF pass was 34 pages; redundant explanations were edited and one table's
column widths corrected. It reaches 30 pages with unchanged readable 12 pt
body type, not blank-page padding or discarded text.

The contents, figure list, and table list are generated in a multi-pass build.
Their physical destinations are checked against the saved layout manifest.
Figure captions and prose cross-references are renumbered for report chapters;
a regression test prevents a reference being rewritten twice.

## Evidence and limits
The same raw 153-run records are recomputed and checked before building.
Ordinary 21/21 completion is distinguished from the separate step-up workflow;
all-eight-scenario results are shown separately. The report does not invent
new model-driven evaluations, per-human approval authentication, or external
benchmark comparisons.

Every report paragraph is verified to survive PDF layout, ignoring running
headers/footers at cross-page joins. Checks also require substantive body
pages, real figures and tables, no figure/text overlap, reference typography,
and correct team/guide details. Every page was rendered and the full report
overview inspected, with individual checks of cover, certificate, contents,
lists, architecture, results, and appendix pages.

DOCX contains editable paragraphs, tables, images, chapter page-break settings,
and separate Roman/Arabic numbering sections. Its contents/list page references
match the verified PDF. Word renderer and font differences can alter pagination;
the DOCX's rendered page count is not independently verified here because no
Word/LibreOffice renderer is installed. The 30-page claim applies to the PDF.
