# Stage-feature distributions

These are plot-only views of the frozen 15-feature geometry tables. Nothing was refitted or decoded. Every recording-delay folder contains two standalone plots for **each of the 15 features**:

- `six_stage/<feature>.png`: all six task stages overlaid.
- `paired_SC_GO/<feature>.png`: Pre-/Post-SC and Pre-/Post-GO in separate side-by-side comparisons.

Matching PDFs and the plotted curve/point-mass CSVs are next to the figures. Stage colors match the original task panels; legend counts are the valid fits contributing to each stage. Smooth curves are Gaussian kernel-density estimates using one bandwidth per feature and recording, shared across the six stages. That bandwidth is calculated from the pooled feature values, before looking at stage labels. The saved `*_method.json` files record each setting.

`mse` is displayed as `log10(MSE)` and `mean_error` as `log10(1 + mean_error / 1e-4)` to make their long-tailed distributions readable. These are display transformations only; the original feature tables and decoding are unchanged. `frac_inside` has a large discrete point mass, so it is shown as empirical trial fractions at the observed values, not as a smooth density. Very similar or overlapping curves indicate limited visible stage separation; none of these descriptive plots is a significance test.
