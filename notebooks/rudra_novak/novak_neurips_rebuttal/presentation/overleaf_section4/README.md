# NeuralFieldManifold Beamer presentation

This directory contains the 39-slide NeurIPS 2026 presentation derived from the
NeuralFieldManifold manuscript and the rebuttal application analyses.

## Build

Compile from this directory with either:

```bash
tectonic presentation.tex --outdir build
```

or a standard TeX Live installation:

```bash
latexmk -pdf -outdir=build presentation.tex
```

The source uses only standard Beamer packages. All paper figures used by the
deck are stored in `assets/`, so the source directory is portable.

## Structure

1. Motivation
2. Theoretical framework and experimental evidence
3. DeepLagField
4. Geometry to behavior

Section 4 contains eleven slides covering mouse-EEG sleep geometry, macaque
motor-LFP reach-direction decoding, and the paper-wide conclusion. Speaker notes are in
`SECTION4_SPEAKER_NOTES.md`.

The compiled deck contains exactly 39 widescreen (16:9) slides.
