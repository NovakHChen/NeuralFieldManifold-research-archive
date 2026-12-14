# NeuralFieldManifold | SfN Poster

## Open and edit

Open **NeuralFieldManifold_SfN_poster.pptx** in PowerPoint. It contains one poster slide, not a conventional slide deck.

- Text, headings, equations, the theory flow diagram, and both numerical tables are editable PowerPoint objects.
- Each scientific panel is a separate image. Move, resize, or replace panels independently. The plotted curves themselves are not editable data series.
- Original panel crops and PDF counterparts are in `assets/paper/` and `assets/decoding/`. Readable adaptations of Figures 6, 11, and 12 are in `assets/readable_quality/` and `assets/readable_training/`. PDFs preserve vectors where the source contains them; a PDF wrapper does not make original raster artwork vector.
- Use PowerPoint's Selection Pane to find objects by descriptive names.
- Do not stretch a panel in only one direction. Keep its aspect ratio.

## Print

**Preferred:** print `NeuralFieldManifold_SfN_poster_PRINT_72x48.pdf` at **100% / actual size**, with a 72 x 48 inch landscape page. Do not apply another 200% enlargement to this PDF.

This matches the [SfN 2026 specified 6 x 4 foot poster board](https://www.sfn.org/meetings/neuroscience-2026/call-for-abstracts/presentation-formats/poster-sessions), checked September 13, 2026.

The PowerPoint slide is deliberately **36 x 24 inches**, at half of the final physical size. When printing directly from PowerPoint or from a new half-size PDF exported after editing, request **200% enlargement to 72 x 48 inches**. A 13 pt text box in PowerPoint therefore prints at 26 pt.

After editing, export a fresh PDF from PowerPoint and confirm the printer's requested final dimensions. The supplied print PDF does not automatically update when you edit the PowerPoint.

## Scientific scope

This is a presentation of existing results. No new model training, nonlinear torus fitting, or decoding was performed to prepare it.

- Macaque V1 reconstruction and macaque motor-cortex decoding use different datasets.
- EEG decoding is within each of 21 recording hours; macaque decoding is within each of 237 LFP recordings, summarized across two animals. Neither analysis is a train-on-one-animal/test-on-another transfer experiment.
- The EEG ablation removes four cached features, not a newly estimated lower-order dynamical model. Its paired result is not significant (`p = 0.0821953`).
- The Table 2 ablation labels follow the saved results and appendix, correcting a swapped label pair in the main manuscript.
- Author names and affiliations follow the supplied September 11, 2026 manuscript. Verify any affiliation updates and add confirmed funding acknowledgements before printing; none were invented.

`SOURCE_AND_METRIC_REFERENCE.md` contains panel-level provenance, metric definitions, and qualifications. `poster_manifest.json` records the layout and asset resolutions for reproducibility.

## Rebuild

The figure-preparation and assembly scripts are included for reproducibility. They use the existing neuralmanifold Python environment and local paper/data sources documented in the manifests. A headless LibreOffice renderer is used to check the actual PowerPoint output. No external document-rendering service receives the poster or data.
