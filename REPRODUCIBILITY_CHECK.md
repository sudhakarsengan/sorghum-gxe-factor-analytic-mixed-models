# Packaging and reproduction check

Date: 2026-12-17

The supplied simulation notebook and reference archive were repackaged without including the manuscript. A fresh execution used the repository CLI, default seed 11, 1,000 bootstrap resamples, AIC selection, yield weight 0.65, default 300 DPI, and the bundled default metadata.

| Check | Result |
|---|---|
| Notebook source compilation | PASS |
| Reference input and output structure | PASS |
| Original output integrity | PASS: 60 files checked with SHA-256 |
| Full default simulation execution | PASS |
| New outputs | 39 PNG figures, 21 CSV tables, run metadata |
| New output ZIP validity | PASS: contents match corresponding generated files |
| Reference vs regenerated CSVs | PASS: all 21 matched using pandas frame comparison with relative tolerance 1e-7 and absolute tolerance 1e-6; exact string values and row/column structure checked |
| Runtime in the preparation environment | Approximately 50 s, CPU, one BLAS thread |

Software used for the full test: Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8, scikit-learn 1.8.0.

This confirms that the packaged default workflow reproduces the supplied simulated numerical artifacts in this environment. It does not independently establish the scientific validity of the model, the source of fixed covariates, the field validity of the results, or portability of every non-default setting. New measured data, alternative designs, future environment prediction, optional weather API access, Colab UI execution and GitHub-hosted CI execution were not tested here.
