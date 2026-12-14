# Source and metric reference

## Source versions

- Manuscript: **NeuralFieldManifold (1).pdf**, September 11, 2026, 45 pages; supplied by the authors.
- Presentation: **NeuralFieldManifold__presentation.pdf**, 42 pages; supplied by the authors.
- Slide numbers below are one-based PDF pages. The substantive conclusion is slide 41; slide 42 is the questions/team slide.
- The poster is a synthesis of existing figures and cached numerical results. No new scientific experiments were run.
- Plot preparation includes faithful panel extraction and redrawing of existing summary values, not re-estimation of biological results.

## Panel inventory

The table lists the panels actually placed in the PowerPoint. Additional faithful crops in the asset folder are available for manual substitutions.

| Poster panel | Source locator | Asset | Exported raster PPI at final print size |
|---|---|---|---:|
| `fig1_concept` | Manuscript Fig. 1, p. 2; a-b: complete conceptual graphic | `assets/paper/fig1_concept.png` | 260.0 |
| `fig4_psd` | Manuscript Fig. 4, p. 10; c | `assets/paper/fig4_psd.png` | 300.1 |
| `fig4_order` | Manuscript Fig. 4, p. 10; d | `assets/paper/fig4_order.png` | 300.1 |
| `fig4_geometry` | Manuscript Fig. 4, p. 10; f | `assets/paper/fig4_geometry.png` | 300.2 |
| `fig17_psd` | Manuscript Fig. 17, p. 41; c | `assets/paper/fig17_psd.png` | 300.0 |
| `fig17_order` | Manuscript Fig. 17, p. 41; d | `assets/paper/fig17_order.png` | 300.1 |
| `fig17_geometry` | Manuscript Fig. 17, p. 41; f | `assets/paper/fig17_geometry.png` | 300.2 |
| `fig18_psd` | Manuscript Fig. 18, p. 42; c | `assets/paper/fig18_psd.png` | 300.2 |
| `fig18_order` | Manuscript Fig. 18, p. 42; d | `assets/paper/fig18_order.png` | 300.1 |
| `fig18_geometry` | Manuscript Fig. 18, p. 42; f | `assets/paper/fig18_geometry.png` | 300.2 |
| `fig2_architecture` | Manuscript Fig. 2, p. 7; middle: DeepLagField network | `assets/paper/fig2_architecture.png` | 300.0 |
| `fig2_fixed_geometry` | Manuscript Fig. 2, p. 7; bottom c-d: fixed AR(3), DLF versus OLS geometry only | `assets/paper/fig2_fixed_geometry.png` | 300.1 |
| `fig2_timevarying_geometry` | Manuscript Fig. 2, p. 7; bottom g-h: time-varying AR(3), DLF versus OLS geometry only | `assets/paper/fig2_timevarying_geometry.png` | 300.0 |
| `fig3_coefficients` | Manuscript Fig. 3, p. 9; a: quasi-periodic and polynomial-drift prediction | `assets/paper/fig3_coefficients.png` | 300.1 |
| `fig3_order_confusion` | Manuscript Fig. 3, p. 9; d: quasi-periodic and polynomial-drift order matrices | `assets/paper/fig3_order_confusion.png` | 300.0 |
| `fig11_quasiperiodic_p3` | Manuscript Fig. 11, p. 29; row 3, column 2; quasiperiodic, p=3 | `assets/readable_training/fig11_quasiperiodic_p3.png` | 300.0 |
| `fig11_polydrift_p3` | Manuscript Fig. 11, p. 29; row 4, column 2; polydrift, p=3 | `assets/readable_training/fig11_polydrift_p3.png` | 300.0 |
| `fig12_training` | Manuscript Fig. 12, p. 29; both: total loss and order accuracy, train/validation | `assets/readable_training/fig12_training.png` | 300.0 |
| `fig5_persistence` | Manuscript Fig. 5, p. 12; a: H0/H1/H2 persistence and Betti-number scatter | `assets/paper/fig5_persistence.png` | 300.1 |
| `fig5_signatures` | Manuscript Fig. 5, p. 12; b: canonical Betti signatures | `assets/paper/fig5_signatures.png` | 300.2 |
| `fig5_null_score` | Manuscript Fig. 5, p. 12; d: torus-score histogram, real versus phase-shuffled null | `assets/paper/fig5_null_score.png` | 300.0 |
| `fig5_sensitivity` | Manuscript Fig. 5, p. 12; e: monkey 2-torus score and mouse 1-torus score | `assets/paper/fig5_sensitivity.png` | 300.0 |
| `fig6_quality` | Manuscript Fig. 6, p. 13; central torus-score versus torus-error scatter only; no marginal densities | `assets/readable_quality/fig6_quality.png` | 300.0 |
| `fig7_torus` | Manuscript Fig. 7, p. 14; A: torus schematic only, with radius annotations | `assets/paper/fig7_torus.png` | 300.1 |
| `fig7_radii` | Manuscript Fig. 7, p. 14; A: R2 and r KDEs only, axes and stage legends | `assets/paper/fig7_radii.png` | 312.1 |
| `eeg_features` | Presentation slide 34; cached results / original embedded artwork | `assets/decoding/eeg_features.png` | 300.0 |
| `eeg_confusion` | Presentation slide 33; cached results / original embedded artwork | `assets/decoding/eeg_confusion.png` | 300.0 |
| `eeg_ablation` | Presentation slide 36; cached results / original embedded artwork | `assets/decoding/eeg_ablation.png` | 300.0 |
| `reaching_task` | Presentation slide 37; cached results / original embedded artwork | `assets/decoding/reaching_task.png` | 300.0 |
| `macaque_features` | Presentation slide 38; cached results / original embedded artwork | `assets/decoding/macaque_features.png` | 300.0 |
| `macaque_animals` | Presentation slide 39; cached results / original embedded artwork | `assets/decoding/macaque_animals.png` | 300.0 |
| `macaque_additive` | Presentation slide 40; cached results / original embedded artwork | `assets/decoding/macaque_additive.png` | 300.0 |

Export PPI is not a claim of recovered detail. Some manuscript figures contain raster artwork; rasterizing their PDF at higher resolution does not restore information absent from the source. The paper-panel manifest records intrinsic embedded resolutions and extraction details. PDF counterparts are supplied for placement in other publishing applications, preserving original vectors where available. The poster embeds suitably sized PNGs, up to approximately 300 PPI at final print size, without attempting to invent additional detail.

### Readability adaptations

- Figures 11 and 6 retain their original data-region pixels inside calibrated, enlarged axes. No histogram counts or scatter coordinates were inferred or re-estimated. Figure 6 omits its marginal density plots and replaces the isolated legend/illustration annotations with a readable legend.
- Figure 12 uses the original PDF curve vertices with larger axis and legend text. Every source curve vertex is retained; no training was repeated or smoothed.
- The four adapted panels use labels of at least 20 pt at final print size. Calibration, preserved-image hashes, source crops, and font checks are recorded in `readable_training_panels.json` and `readable_quality_panels.json`.
- Other manuscript panels preserve the original artwork. Small embedded annotations remain source-limited; the poster adds larger explanatory labels and includes the original crops for closer inspection.

## Table 2 correction

The main manuscript Table 2 reverses the labels attached to the `no_ar` and `no_p` result rows. The poster follows `notebooks/rudra_novak/fixing_model/ablation_results.csv`, consistent with Appendix Table 6 and the supplied presentation:

| Ablation | Coefficient MSE | Signal MSE | Relative order error |
|---|---:|---:|---:|
| Full | 0.00439 | 0.18379 | 0.30113 |
| No AR loss | 0.65213 | 0.74777 | 0.30075 |
| No order loss | 0.00466 | 0.18348 | 0.53448 |
| No energy loss | 0.00376 | 0.18459 | 0.29885 |
| No smoothness loss | 0.01545 | 0.17845 | 0.30053 |

The `no_p` notebook configuration removes the order-classification term. Labels describe the saved ablation experiment; no ablation was rerun for the poster. Table 3 retains all numerical values and metric columns from manuscript p. 11, with DeepLagField moved to the first data row for readability. Table 3's order stability is a separately reported metric, not relabeled as exact-order accuracy.

## Theory and reconstruction

- `p` is AR order; `K` is the number of sustained oscillatory modes/circular factors; `m` is the number of lag coordinates; `tau` is the sampling delay. They are not interchangeable.
- The minimal `2K` construction is the paper's idealized oscillatory result, not a universal empirical embedding-dimension guarantee.
- Local stationarity, mode independence/separation, suitable delays, phase coverage, and noise margins matter. Poorly resolved factors can obscure empirical topology.
- Reconstruction examples: macaque V1 AR(4), R-squared 0.983; mouse hippocampal LFP AR(3), R-squared 0.987; mouse cortical EEG AR(4), R-squared 0.986. These quantify sample prediction, not behavioral decoding.
- Figure 11 panels are explicitly selected examples: quasiperiodic and polynomial drift, each order 3. They do not represent a new pooled summary across every benchmark condition.
- Figure 12's displayed order criterion is `abs(predicted order - true order) <= 1`, not exact-order correctness.
- Persistent-feature counts `(1,2,1)` in 46% of V1 windows and `(1,1,1)` in 40% are empirical summaries from the manuscript. A partially resolved signature is not identified as a unique manifold, and successful curve fitting alone does not prove topology.
- Figure 6 illustrates geometric-quality metrics, not decoding performance; torus score and error are related fit-based measures, not independent evidence of biological causality.

## EEG decoding

- Source: `tables/eeg_reviewer_feature_summary.csv` and the corresponding cached decoding summaries under the rebuttal folder.
- Three classes: Wake, NREM, REM. Balanced five-fold LDA is run within each valid recording hour. The 21 hours are not 21 independent animals, nor a leave-hour-out transfer evaluation.
- The confusion matrix averages row-normalized class recalls across these hours; its entries are not per-class F1.
- Feature bars show mean macro-F1 and sample SD across hours. Single bands are delta (0.5-4 Hz), theta (4-8), alpha (8-12), sigma (12-16), beta (16-30), and low gamma (30-50).
- Torus features comprise 15 cached coordinates: R1, R2, minor_radius; mse, mean_error, frac_inside; direction_xyz, u_axis_xyz, v_axis_xyz. Orientation describes the fitted shape's pose in the embedding coordinates, not anatomical orientation.
- Radius ablation retains R1, R2, and the nine orientation coordinates (11D). It removes minor_radius and the three fit-quality terms. It is feature removal from the same fitted model, not an ellipsoid fit or a test of correctly inferred AR order.
- Full-vector F1 = 0.6697563; reduced-vector F1 = 0.6512669; paired two-sided Wilcoxon p = 0.08219528198242188, 21 pairs. This difference is not significant at 0.05.
- The all-band six-feature vector, not displayed in the slide-34-derived panel, achieves F1 = 0.6957177. Therefore the poster makes no claim that torus features outperform the complete spectral vector.

## Macaque decoding

- Source: the motor-LFP `*_pertrace_tau_dim.csv` summaries and additive-comparison tables.
- The motor task is separate from macaque V1 reconstruction. Two macaques reach in six directions; short/long preparatory delays are task conditions, not extra direction classes in the displayed decoder.
- Use 237 full-six-direction LFP recordings: 135 from M and 102 from T. These are unique LFP recordings, not duplicated neuron-LFP pairs or independent animals.
- Balanced five-fold LDA is fitted within each recording. Pooled means aggregate per-recording scores; by-animal results summarize recordings separately. There is no train-M/test-T transfer claim.
- Torus uses 15 cached nonlinear-fit features with the existing per-trace delay/dimension choices. No torus refitting was performed. These geometric fits are distinct from training the DeepLagField network.
- Single-band features use delta (2-4 Hz), theta (4-8), alpha (8-13), beta (13-30), and low gamma (30-55). Relevant band is fixed beta, not selected post hoc. Average PSD is one scalar; the all-band vector contains five features, not an average.
- Torus + Relevant band and Torus + Average PSD each contain 16 features. The displayed additive tests compare each combined vector with its standalone scalar baseline.
- Mean macro-F1: torus 0.1806243; beta 0.1565289; Average PSD 0.1585163; torus + beta 0.1856414; torus + Average PSD 0.1885008.
- Paired Wilcoxon tests with the saved Holm correction: torus + beta vs beta, p = 1.118596e-20; torus + Average PSD vs Average PSD, p = 7.680959e-22. Stars refer to these comparisons, not comparisons against theoretical chance.
- The five-feature all-band vector achieves F1 = 0.2115763. Adding torus yields 0.2093295; the paired difference is not significant (Holm p = 0.372379).
- Error bars are SD across LFP recordings. Recording-level paired tests do not establish an animal-population effect: LFPs are nested within sessions and only two animals.

## Interpretation and printing checks

- Dashed `1/C` lines are class-count references. They are not empirical permutation-derived null distributions for macro-F1.
- Decoding demonstrates illustrative behavioral information, not state-of-the-art prediction, uniquely non-spectral information, or universal toroidal topology.
- Joint multichannel analysis, other measurement modalities, and freely moving/spontaneous behavior remain future empirical tests. Calcium and transmitter reporters require appropriate sampling and measurement models.
- Follow the README's size instructions: half-size PowerPoint enlarged 200%, or the provided 72 x 48 inch PDF printed at 100%.
- The author list and affiliations match the latest supplied manuscript, even where an older presentation differs. Confirm updates and funding acknowledgements before printing.

## External source links

- Code and tutorials: https://erfanzabeh.github.io/NeuralFieldManifold/
- Macaque reaching task paper: https://academic.oup.com/cercorcomms/article/1/1/tgaa017/5836290
- Macaque motor dataset: https://doi.gin.g-node.org/10.12751/g-node.ib7wgy/
- SfN 2026 board dimensions: https://www.sfn.org/meetings/neuroscience-2026/call-for-abstracts/presentation-formats/poster-sessions
