# SfN poster implementation

Approved specification: the user's 72 x 48 inch, three-column poster plan.

- [complete] Extract independently movable, source-labeled scientific panels.
- [complete] Prepare decoding panels and verify reported metrics.
- [complete] Assemble editable 36 x 24 inch PowerPoint.
- [complete] Render and inspect PowerPoint; export 72 x 48 inch print PDF.
- [complete] Verify sources, edits, readability, and deliver a labeled asset package (172 files; ZIP integrity verified).

Decisions:
- Work only in this new poster directory on the existing novak branch; do not change or commit earlier slides or analyses.
- Preserve the latest manuscript title, author list, and affiliations.
- Use the saved ablation CSV's row labels for Table 2; document the manuscript row-label reversal.
- No model training or new decoding. Cached numerical results and supplied figures are the evidence sources.
- Artwork remains individual panels; text, tables, equations, and explanatory diagrams are native PowerPoint elements.
