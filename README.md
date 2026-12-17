# Sorghum Genotype-by-Environment Interaction and Grain Yield Stability

**A Python workflow for factor-analytic mixed models, multi-environment trials, yield–stability analysis and mega-environment identification**

This repository contains the analysis notebook, a command-line execution utility, example inputs, detailed documentation, and a complete reference output snapshot. It is designed to demonstrate how genotype-by-environment interaction (G×E) can be analysed in a multi-environment trial (MET) using a two-stage mixed-model approach, and how model-derived genetic effects can be combined with traditional stability metrics and environmental covariates.

> **Data provenance:** The supplied notebook ran in **simulation mode**. The 352 plot records and all 39 reference figures and 21 reference tables are outputs of that simulation. They are not verified observations from agricultural field trials. Named genotypes and locations are scenario labels; environmental covariates are fixed notebook inputs, not independently authenticated measurements. Do not describe these numerical outputs as measured or field-validated findings.

## Contents

1. [Purpose and objectives](#1-purpose-and-objectives)
2. [Repository structure](#2-repository-structure)
3. [Trial design and data](#3-trial-design-and-data)
4. [Installation and quick start](#4-installation-and-quick-start)
5. [Configuration](#5-configuration)
6. [Analytical methodology](#6-analytical-methodology)
7. [Reference simulation results](#7-reference-simulation-results)
8. [Outputs and interpretation](#8-outputs-and-interpretation)
9. [Using measured trial data](#9-using-measured-trial-data)
10. [Reproducibility and verification](#10-reproducibility-and-verification)
11. [Limitations and responsible interpretation](#11-limitations-and-responsible-interpretation)
12. [Troubleshooting](#12-troubleshooting)
13. [GitHub upload instructions](#13-github-upload-instructions)
14. [Citation, permissions and maintenance](#14-citation-permissions-and-maintenance)

## 1. Purpose and objectives

Yield ranking may change across growing locations and years. Genotype main effects alone cannot represent differential response to environmental conditions, so the pipeline estimates genetic covariance across environments, examines crossover interactions and summarizes both performance and stability.

The workflow is intended to:

- Characterize the trial structure and environmental covariates.
- Estimate replication-adjusted genotype yields and trial precision.
- Compare homogeneous and heterogeneous plot-level residual variance structures.
- Partition genetic, genotype-by-location, genotype-by-year and higher-order interaction variance.
- Compare Identity, Diagonal and rank-one to rank-three factor-analytic (FA) covariance structures via restricted maximum likelihood (REML).
- Assess relative genotype prediction in leave-one-environment-out (LOEO) folds.
- Identify groups of environments associated with positively correlated genetic response.
- Compute best linear unbiased predictions (BLUPs), prediction accuracy and model-based heritability.
- Rank genotypes with Weighted Average of Absolute Scores (WAASB) and its yield–stability extension (WAASBY).
- Compare model-based stability with conventional stability statistics and AMMI/GGE biplots.
- Explore environmental correlates of the FA loadings and summarize testing-network redundancy.

The workflow is CPU-only and requires no GPU or proprietary statistical software.

![Analysis workflow](results/simulated_reference/figures/01_workflow.png)

*Figure: Workflow from the supplied simulation run.*

## 2. Repository structure

```text
sorghum-gxe-fa/
├── README.md
├── requirements.txt
├── .gitignore
├── .gitattributes
├── .github/
│   └── workflows/check.yml
├── notebooks/
│   └── Sorghum_GxE_FA_pipeline.ipynb
├── scripts/
│   ├── run_pipeline.py
│   └── verify_repository.py
├── data/
│   ├── README.md
│   ├── simulated_plot_yield.csv
│   ├── genotype_metadata.csv
│   └── environment_metadata.csv
├── docs/
│   ├── DATA_DICTIONARY.md
│   ├── OUTPUT_CATALOGUE.md
│   └── REPRODUCIBILITY_CHECK.md
└── results/
    └── simulated_reference/
        ├── README.md
        ├── SHA256SUMS.txt
        ├── figures/                 # 39 original 300-DPI PNGs
        └── tables/                  # 21 original CSV outputs
```

| Component | Purpose |
|---|---|
| [Analysis notebook](notebooks/Sorghum_GxE_FA_pipeline.ipynb) | Canonical computational source; all analyses and plots in sequence. The saved notebook is output-cleared for Git version control. |
| [CLI runner](scripts/run_pipeline.py) | Executes the same notebook cells without Jupyter and accepts run settings from the command line. |
| [Example data](data/simulated_plot_yield.csv) | Four-column input CSV corresponding to the archived synthetic plots. |
| [Data dictionary](docs/DATA_DICTIONARY.md) | Input schema, metadata, units and requirements. |
| [Reference outputs](results/simulated_reference/) | Preserved figures/tables supplied by the user; never overwritten by the default CLI run. |
| [Output catalogue](docs/OUTPUT_CATALOGUE.md) | All 39 figures and 21 tables with descriptions and links. |
| [Integrity checker](scripts/verify_repository.py) | Checks code syntax, input consistency, output dimensions and SHA-256 file digests; optionally validates a new output archive. |
| [GitHub workflow](.github/workflows/check.yml) | Runs the repository integrity check on pushes, pull requests and manual dispatch. |

No manuscript or manuscript proof is included.

## 3. Trial design and data

### 3.1 Reference design

| Design element | Configuration |
|---|---|
| Crop | Sorghum |
| Trait | Grain yield (kg/ha) |
| Experimental structure | Randomized complete block design (RCBD) in each environment |
| Genotypes | 10 (5 hybrids and 5 open-pollinated varieties) |
| Trial environments | 12 site-year combinations |
| Location labels | Hyderabad, Akola, Parbhani, Udaipur |
| Years | 2022, 2023, 2024 |
| Planned replications per environment | 3 |
| Planned plots | 10 × 12 × 3 = 360 |
| Simulated lost plots | 8 |
| Retained observations | 352 |
| Genetic response scenario | Two latent factors, site crossover, genotype/year effects, heterogeneous error and block effects |
| Default random seed | 11 |

Genotype mapping:

| Code | Genotype | Type |
|---|---|---|
| G1 | CSH 13 | Hybrid |
| G2 | CSH 14 | Hybrid |
| G3 | CSH 16 | Hybrid |
| G4 | CSH 25 | Hybrid |
| G5 | CSH 30 | Hybrid |
| G6 | CSV 15 | OPV |
| G7 | CSV 20 | OPV |
| G8 | CSV 23 | OPV |
| G9 | CSV 27 | OPV |
| G10 | SPV 462 | OPV |

| Environment IDs | Location label | Year order |
|---|---|---|
| E1–E3 | Hyderabad | 2022, 2023, 2024 |
| E4–E6 | Akola | 2022, 2023, 2024 |
| E7–E9 | Parbhani | 2022, 2023, 2024 |
| E10–E12 | Udaipur | 2022, 2023, 2024 |

The supplied fixed covariates are seasonal rainfall, flowering-window rainfall, mean maximum and minimum temperature, growing degree days (GDD), soil pH, soil organic carbon (SOC), total nitrogen and the three-month Standardized Precipitation Evapotranspiration Index (SPEI-3). The helper for weather retrieval is disabled by default. See [metadata and schema](docs/DATA_DICTIONARY.md).

### 3.2 Plot-level input format

The required CSV has one row per observed plot, with exact case-sensitive headers:

```csv
env,genotype,rep,yield
E1,CSH 13,1,4493.7
E1,CSH 14,1,4493.6
E1,CSH 25,1,4369.6
```

These are the first three rows of the included synthetic example; they are not measured field observations. A lost plot is represented by an absent row, not a zero or invented yield. The input validator requires recognized IDs, valid replications, unique plot keys, finite nonnegative yields and at least two retained plots in every genotype×environment cell.

## 4. Installation and quick start

### Option A — Google Colab

1. Extract the repository ZIP.
2. Open [Google Colab](https://colab.research.google.com/).
3. Choose **File → Upload notebook**, select `notebooks/Sorghum_GxE_FA_pipeline.ipynb`.
4. Choose a Python CPU runtime. No GPU is required.
5. Keep `DATA_CSV = None` (default) for the reproducible simulation.
6. Choose **Runtime → Run all** and wait for the final export cell.
7. Retrieve `met_gxe_outputs.zip` via the final download cell or Colab's Files panel.

If imports fail, install the packages listed in `requirements.txt` in a separate first cell and restart the runtime. For a CSV run, upload the CSV, then set `DATA_CSV` to its path (for example `"/content/your_trial.csv"`) before running. Colab's environment is temporary; download generated results before disconnecting. The notebook itself does not require the rest of the repository to execute its default simulation.

### Option B — Local command-line execution

The package was prepared for Python 3.12. The exact core package versions are recorded in [requirements.txt](requirements.txt). Older Python/library combinations were not verified.

Linux/macOS:

```bash
cd sorghum-gxe-fa
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/verify_repository.py
python scripts/run_pipeline.py
```

Windows PowerShell:

```powershell
cd sorghum-gxe-fa
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts\verify_repository.py
.venv\Scripts\python.exe scripts\run_pipeline.py
```

The CLI default creates `runs/demo/met_outputs/` and `runs/demo/met_gxe_outputs.zip`. Existing generated runs are protected: use a unique `--output-dir` on subsequent executions.

Run the provided CSV rather than regenerate it:

```bash
python scripts/run_pipeline.py --data data/simulated_plot_yield.csv --output-dir runs/input_example
```

Run with a different configuration:

```bash
python scripts/run_pipeline.py --seed 11 --bootstrap 1000 --yield-weight 0.65 --selection AIC --dpi 300 --output-dir runs/analysis_01
```

Verify a completed generated run:

```bash
python scripts/verify_repository.py --run-dir runs/analysis_01
```

Show all CLI arguments:

```bash
python scripts/run_pipeline.py --help
```

### Option C — Local Jupyter notebook

After installing the dependencies:

```bash
python -m notebook
```

Open the notebook, select the installed environment as the kernel and run all cells. Notebook execution writes files relative to its working directory. Run from a fresh working folder or back up existing outputs first, because notebook execution (unlike the CLI) does not prohibit overwriting previous filenames.

Runtime depends on CPU, BLAS configuration and rendering. The original supplied notebook recorded approximately 121 seconds. The CLI uses a noninteractive Matplotlib backend and defaults BLAS thread counts to one when these settings are not already defined.

## 5. Configuration

| Notebook variable | CLI equivalent | Default | Role |
|---|---|---:|---|
| DATA_CSV | --data | None | Read an input CSV rather than simulate plots. |
| SEED | --seed | 11 | Random-number seed for simulation and bootstrap. |
| N_BOOT | --bootstrap | 1000 | Number of environment-block bootstrap resamples. |
| THETA_Y | --yield-weight | 0.65 | Yield contribution to WAASBY; stability receives 0.35. |
| SEL_CRIT | --selection | AIC | Choose the full-data covariance model with minimum AIC or BIC. |
| RG_CUT | Edit setup cell | 0.65 | Correlation cutoff used for average-linkage clustering. |
| RG_REDUND | Edit setup cell | 0.90 | Genetic correlation criterion for redundant pairs. |
| KNN_LOEO | Edit setup cell | 3 | Number of nearest training environments used to estimate withheld FA loadings. |
| DPI | --dpi | 300 | Saved image resolution. |
| FETCH_NASA_POWER | Edit weather cell | False | Optional daily weather fetch; requires internet and verified dates. |

The setup cell also accepts environment variables MET_DATA_CSV, MET_SEED, MET_N_BOOT, MET_THETA_Y, MET_SEL_CRIT and MET_DPI, which are set by the CLI. Settings are independent from the archived reference outputs.

## 6. Analytical methodology

### 6.1 Environment characterization

The code plots scenario site coordinates, standardizes the nine covariates by sample standard deviation, visualizes Pearson correlation, and applies singular value decomposition (SVD) to standardized environmental variables for principal component analysis (PCA). Optional weather covariate helpers compute GDD as the sum of positive daily mean temperatures above a 10 °C base. The example weather-fetch dates are scenario defaults, not verified crop phenology.

### 6.2 Plot-level exploration and Stage 1 RCBD

The exploratory panels visualize yield distributions, environment-specific means and changes in genotype rank. For environment j, the fixed-effects model is:

```text
y_ijr = μ_j + genotype_ij + block_r(j) + ε_ijr
```

Ordinary least squares with a replication and genotype design matrix provides least-squares means and estimated sampling variances. Coefficient of variation (CV) is residual standard deviation divided by environment mean, multiplied by 100. ANOVA-based heritability uses the estimated genetic variance divided by genetic variance plus residual variance per planned replication. Adjusted means Y and their diagonal error variances D feed Stage 2; the off-diagonal covariance of adjusted means is not propagated.

### 6.3 Plot-level REML and variance structure

The mixed model is represented as

```text
y = Xβ + Σ_k Z_k u_k + ε
Cov(y) = Σ_k σ²_k Z_k Z_kᵀ + R
```

R1 uses a common error variance and R2 uses one error variance per environment. The code minimizes the restricted likelihood objective with Cholesky-based matrix computations and analytic gradients, estimating variance parameters on a log scale. Yield is temporarily scaled to tonnes per hectare for numerical stability and reported in kg/ha afterward. A location-by-year model separates genotype, genotype×location, genotype×year, genotype×location×year, replicate and residual contributions. Fixed-effect Wald tests and likelihood-ratio tests are exploratory and use approximate reference distributions.

### 6.4 Stage 2 factor-analytic covariance fitting

For adjusted means of genotype i across E environments:

```text
y_i = β + a_i + e_i
a_i ~ N(0, Σ)
e_i ~ N(0, D_i)
Cov(y_i) = Σ + D_i
```

Candidate structures:

| Model | Genetic covariance Σ | Variance parameters in reference design |
|---|---|---:|
| Identity | σ²G J + σ²GE I | 2 |
| Diagonal | σ²G J + diag(ψ) | 13 |
| FA1 | Λ₁Λ₁ᵀ + diag(ψ) | 24 |
| FA2 | Λ₂Λ₂ᵀ + diag(ψ) | 35 |
| FA3 | Λ₃Λ₃ᵀ + diag(ψ) | 45 |

J is an all-ones matrix, I is an identity matrix, Λ is an environment-by-factor loading matrix, and ψ is the vector of positive specific variances. A lower-triangular loading parameterization supports identifiability; fitted loadings are rotated to principal axes for plotting. Factor signs are conventional rather than intrinsically meaningful.

The code uses L-BFGS-B and analytic gradients. AIC = −2 log L + 2p; BIC = −2 log L + p log(n_eff), where p is the count of covariance parameters and n_eff is the residual observation count used by the code. Model selection is by the configured information criterion. FA2 is used for two-dimensional factor interpretation if the selected model does not contain at least two factors.

### 6.5 LOEO evaluation

For each of 12 environments:

1. Remove that environment from Stage 2 covariance fitting.
2. Standardize covariates using training environments only.
3. Refit each of the five model structures to the remaining 11 environments (60 refits in total).
4. For FA models, use inverse-distance-weighted loadings from the nearest three training environments, then combine them with genotype factor-score BLUPs. For baseline structures, use the genotype main-effect BLUP.
5. Center genetic predictions and add the **observed withheld environment mean**.
6. Compare with withheld replication-adjusted genotype means using Pearson correlation and RMSE.

Mean correlation is the arithmetic mean of per-environment correlations. RMSE is pooled across genotype–environment prediction records. The bootstrap samples entire environment blocks, not individual plots; the 2.5th and 97.5th percentiles give nominal 95% intervals. Wilcoxon signed-rank comparisons use paired per-environment correlations versus the selected model.

**Interpretation:** Using the observed withheld mean permits a comparison of within-environment genotype differences; it does not demonstrate prediction of absolute yield in a completely unobserved environment.

### 6.6 Genetic correlations and mega-environments

For environments j and k, genetic correlation is

```text
r_g(j,k) = Σ_jk / sqrt(Σ_jj Σ_kk)
```

Factor communality is the sum of squared factor loadings divided by total genetic variance for that environment. Average-linkage hierarchical clustering uses dissimilarity 1−r_g and the configured cutoff 0.65. The resulting clusters are labelled ME1, ME2, etc., in descending cluster-size order. Average linkage does not guarantee that every within-cluster pair exceeds the cutoff.

### 6.7 Genotype prediction and stability

Genetic effects are predicted using the fitted covariance and generalized least-squares environment effects. The predicted yield matrix is the fixed environment mean plus the genetic BLUP. Overall yield is the equally weighted average across environments. Accuracy is based on the prediction-error variance (PEV); Cullis heritability is based on the average PEV of genotype contrasts, conditional on fitted covariance parameters. For a model with genetic contrast variance 2σ²_G, the estimate is 1 − mean(PEV_diff)/(2σ²_G).

The predicted matrix is double-centered to isolate G×E, then decomposed with SVD. The notebook constructs scaled genotype IPCA scores and calculates WAASB:

```text
GE_ij = ŷ_ij − mean_i(ŷ) − mean_j(ŷ) + grand_mean(ŷ)
WAASB_i = Σ_k |IPCA_ik| EP_k / Σ_k EP_k
```

EP is the percentage of interaction variance in the corresponding interaction principal component axis (IPCA). Lower WAASB indicates a smaller interaction magnitude. Yield and reversed WAASB are each min–max scaled to 0–1 before calculating

```text
WAASBY_i = θ × scaled_yield_i + (1−θ) × scaled_stability_i
```

Higher WAASBY is preferred for the chosen trade-off. The notebook also plots rank sensitivity for yield weights from 0.50 to 0.80. Quadrants use the grand mean BLUP yield and mean WAASB as boundaries: I = high yield/low WAASB; II = high yield/high WAASB; III = low yield/low WAASB; IV = low yield/high WAASB.

### 6.8 Classical stability, AMMI and GGE

Classical indices are computed from raw genotype–environment cell means:

| Metric | Interpretation |
|---|---|
| Wricke ecovalence (W²) | Lower summed squared interaction contributions suggest stability. |
| Shukla stability variance | Lower estimated genotype-specific interaction variance suggests stability. |
| Finlay–Wilkinson slope (b) | b near one indicates average environmental responsiveness; b greater/less than one indicates higher/lower responsiveness. |
| Eberhart–Russell deviation variance | Smaller deviation from regression indicates more predictable response; read together with slope and yield. |
| Lin–Binns superiority measure | Lower squared distance from each environment's best observed mean. |
| AMMI stability value (ASV) | Smaller weighted two-axis interaction score magnitude. |

Additive Main Effects and Multiplicative Interaction (AMMI) applies SVD to the double-centered interaction matrix. Gollob-style approximate F-tests summarize IPCA importance. Genotype plus Genotype-by-Environment (GGE) biplots remove environment means but retain genotype and interaction effects; different singular-value partitions support which-won-where, discrimination/representativeness, and mean/stability views. Biplot winners are two-dimensional approximations, not necessarily raw-observation winners.

### 6.9 Environmental drivers and testing-network efficiency

Pearson correlations link FA loadings to covariates. Two-component Partial Least Squares (PLS) regression summarizes multivariate associations with variable importance in projection (VIP) and descriptive R²/Q² statistics. Genotype-wise regression relates interaction residuals to flowering rain, GDD and total nitrogen. These associations are exploratory—not causal—and the PLS leave-one-out calculation uses full-data loadings and standardization.

The network highlights environment pairs above the redundancy correlation threshold. The information score is 1 − maximum correlation with another environment. The notebook also computes a separate candidate-site score based on normalized GGE vector length plus cosine of the angle to the average-environment axis. These simple screening heuristics are not substitutes for prospective trial-network design or cost optimization.

## 7. Reference simulation results

All values in this section are transcribed or rounded from the supplied simulation outputs, not new field evidence. Exact values are available in the linked CSVs.

### 7.1 Residual variance comparison

| Model | AIC | BIC |
|---|---:|---:|
| R1 homogeneous | 4656.53 | 4671.84 |
| R2 heterogeneous | 4671.01 | 4728.44 |

The archived run prefers R1 by AIC/BIC. The supplied implementation nevertheless carries R2's environment-specific residual estimates into later precision and stability calculations; it does not switch downstream estimates based on this model-selection result. This is a methodological choice in the source notebook, not evidence that R2 was preferred.

### 7.2 Covariance model comparison

| Model | AIC | BIC | Mean LOEO r | LOEO RMSE (kg/ha) | Common-factor variance (%) |
|---|---:|---:|---:|---:|---:|
| Identity | 1524.45 | **1529.81** | 0.558 | 552.31 | — |
| Diagonal | 1520.80 | 1555.67 | 0.551 | 550.61 | — |
| FA1 | 1495.90 | 1560.27 | 0.729 | 420.25 | 76.58 |
| FA2 | **1495.17** | 1589.04 | 0.829 | 389.32 | 87.76 |
| FA3 | 1501.78 | 1622.48 | 0.833 | 385.77 | 92.07 |

Default AIC selects FA2; BIC selects Identity. FA3 achieves marginally better LOEO RMSE but has higher AIC/BIC. For FA2, the supplied nominal 95% environment-bootstrap intervals were 0.80–0.86 (correlation) and 354–423 kg/ha (RMSE). Selection is criterion-dependent and is not an independent proof of superiority.

![Reference simulated model comparison](results/simulated_reference/figures/13_model_comparison.png)

### 7.3 Genotype and mega-environment summaries

- Grand mean plot yield: **3,877.2 kg/ha**.
- FA2 common-factor variance: **87.76%**.
- Reported Cullis heritability: **0.984**; mean model-based prediction accuracy approximately **0.941** (from saved notebook execution logs).
- ME1: E1–E9; ME2: E10–E12.
- Highest simulated overall BLUP: CSH 30 (4,540.8 kg/ha).
- Highest simulated WAASBY: CSV 20 (0.834).
- Example high-yield/stable quadrant: CSV 20, CSH 13, CSV 15 and CSH 25.
- Top predicted yield in ME1: CSH 30 (5,087.7 kg/ha); ME2: CSV 27 (4,242.3 kg/ha).
- Eight reference environment pairs met the 0.90 redundancy cutoff.

Top five by reference WAASBY:

| Rank | Genotype | Overall BLUP (kg/ha) | WAASB | WAASBY | Quadrant |
|---:|---|---:|---:|---:|---|
| 1 | CSV 20 | 4249.29 | 8.147 | 0.834 | I |
| 2 | CSH 13 | 4212.22 | 8.761 | 0.811 | I |
| 3 | CSV 15 | 3919.81 | 4.904 | 0.731 | I |
| 4 | CSH 16 | 4285.72 | 20.861 | 0.695 | II |
| 5 | CSH 25 | 3908.54 | 7.780 | 0.691 | I |

![Reference simulated yield and stability](results/simulated_reference/figures/25_waasb_quadrants.png)

![Reference simulated dashboard](results/simulated_reference/figures/39_summary_dashboard.png)

## 8. Outputs and interpretation

The reference snapshot contains **39 PNG figures at nominal 300 DPI** and **21 CSV tables**, all retained from the source ZIP. The [complete output catalogue](docs/OUTPUT_CATALOGUE.md) describes every file, including model comparison, precision, covariance matrices, fold predictions, stability, biplots and testing-network plots.

Start with:

| What to investigate | Recommended artifact |
|---|---|
| Model fit and prediction | [Model comparison CSV](results/simulated_reference/tables/gxe_model_comparison.csv) |
| Trial precision | [Trial statistics CSV](results/simulated_reference/tables/trial_statistics.csv) |
| Fold-level predictions | [LOEO predictions CSV](results/simulated_reference/tables/loeo_predictions.csv) |
| Genetic correlation and grouping | [Correlation matrix](results/simulated_reference/tables/genetic_correlations.csv), [dendrogram](results/simulated_reference/figures/17_genetic_correlation_dendrogram.png) |
| Yield and stability ranking | [BLUP/stability CSV](results/simulated_reference/tables/genotype_blup_stability.csv) |
| Site discrimination | [Environment information CSV](results/simulated_reference/tables/environment_information.csv) |
| Overall view | [Summary dashboard](results/simulated_reference/figures/39_summary_dashboard.png) |

A newly executed notebook also generates `run_metadata.json` (data mode, configuration, selected and interpretation models, software versions, design counts and validation caveat) inside `met_outputs/`. The archived snapshot is unchanged and does not retroactively contain that new file. Figure 21 is conditional on at least two mega-environments.

## 9. Using measured trial data

1. Obtain authorized plot-level trial data with actual grain yields and plot identifiers.
2. Confirm that environment, genotype and replicate identifiers match notebook metadata.
3. Ensure yields are in kg/ha; convert tonnes/ha to kg/ha by multiplying by 1,000 if necessary.
4. Audit duplicates, missing observations, non-finite values and field-book inconsistencies. Do not fill missing plots with invented yields.
5. Replace the notebook's inline genotype and environment metadata with documented corresponding measurements. The exported metadata CSVs are reference copies and are not automatically read.
6. Supply actual sowing, maturity and flowering dates and source records when recomputing weather. Confirm soil/covariate measurement units, the nitrogen and SOC scales, and temporal alignment.
7. Run the CLI with the CSV and a fresh output directory, then review all diagnostic plots, convergence, rank and model limitations.
8. Validate on genuinely independent environments without using their observed means if the intended task is absolute yield forecasting.

```bash
python scripts/run_pipeline.py --data /path/to/authorized_trial.csv --output-dir runs/measured_trial
```

**Design constraint:** The original analysis is tailored to the 10-genotype, 12-environment, three-replication, four-location, three-year layout. Several simulation arrays, axes, plot dimensions, geographic limits, colors and factor views are fixed to that layout. Arbitrary new layouts, fully missing genotype×environment cells, random year effects beyond the original simulation and different replication structures require substantive adaptation and verification.

## 10. Reproducibility and verification

The packaged default simulation was executed end-to-end during preparation (approximately 50 seconds on CPU). It regenerated 39 figures and 21 CSVs, and all 21 regenerated tables matched the archived tables within the documented numerical tolerance. See [reproduction check](docs/REPRODUCIBILITY_CHECK.md).

- The reference data/outputs are preserved byte-for-byte from the supplied output archive; SHA-256 digests are recorded in `results/simulated_reference/SHA256SUMS.txt`.
- The canonical notebook has no stored output blobs; reference figures and tables are external, making Git diffs smaller.
- Default seed, bootstrap count, weights, model-selection criterion and DPI are retained from the original notebook.
- All core dependencies are pinned to versions available in the preparation/test environment; the software versions of the original Colab execution were not recorded.
- The CLI runs the same notebook cells, rather than maintaining a second copy of the numerical algorithms.
- A default rerun may differ in floating-point rounding, model optimization and image rendering across library versions/platforms. Do not assume bit-for-bit equivalence for future regenerated outputs.
- The integrity checker compiles notebook code, checks archive digests, validates the fixed input counts, five model labels, 600 LOEO prediction records, correlation matrix and optional result archive. This is a repository consistency check, not a statistical proof of correctness.
- The GitHub workflow performs the lightweight integrity check. It does not automatically execute 60 REML refits or certify model validity.

## 11. Limitations and responsible interpretation

1. **Synthetic design:** The archived results reflect a particular simulation with deliberately generated crossover structure; real-world genotype or location recommendations cannot be inferred.
2. **LOEO target centering:** RMSE and r assess relative genotype differences because the held-out mean is supplied. Absolute yield forecasting requires a separate mean model trained only on permitted inputs.
3. **Small number of genotypes and environments:** FA rank estimation, boundary parameters, correlation estimates and environment-block bootstrap intervals may be unstable with 10 genotypes and 12 environments.
4. **Selection and inference:** AIC, BIC and predictive metrics can disagree. Adjacent model likelihood-ratio p-values in the notebook are descriptive; standard chi-square assumptions do not always hold for non-nested or boundary-constrained FA structures. Approximate Wald, classical ANOVA/stability and pairwise tests require independent methodological review.
5. **Two-stage covariance approximation:** Only diagonal Stage 1 error variances are used, omitting within-environment covariance among adjusted means.
6. **Residual structure:** R2 residual estimates are used downstream even when R1 has lower AIC/BIC.
7. **Exploratory environmental interpretation:** Correlated covariates and only 12 environments limit inference. The descriptive PLS Q² is not nested validation; no causal interpretation is supported, and the correlation p-values are not multiplicity-adjusted.
8. **Prediction uncertainty:** PEV/accuracy and plotted intervals are conditional on estimated parameters and are not independently calibrated prediction intervals for future field observations.
9. **Numerical checks:** The source suppresses warnings and does not systematically export every optimizer convergence status; reruns should inspect optimization quality and stability before use with measured data.
10. **Trial network:** Clustering, test-site scores and redundancy are heuristic screens. Field agronomics, seed availability, costs, target environments and prospective validation remain essential.

## 12. Troubleshooting

| Symptom | Action |
|---|---|
| ModuleNotFoundError | Install requirements in the active virtual environment/kernel; restart notebook after changes. |
| FileNotFoundError | Provide an existing CSV using an absolute or correct relative path. In Colab, upload CSV to session storage. |
| Missing columns or invalid IDs | Use the exact four input column names and notebook scenario metadata; see the data dictionary. |
| Duplicate/missing plot cells | Verify field records. Remove duplicate records only after resolving their provenance; the pipeline does not support completely missing genotype×environment cells. |
| Existing CLI output directory | Choose a new `--output-dir` to avoid overwriting previous runs. |
| Singular matrix, invalid estimates, or nonconvergence | Review constants, extreme values, rank, coverage and model fit. Do not report failed estimates. |
| Memory/runtime issues | Use CPU thread limits, lower DPI for exploratory runs, or fewer bootstrap draws; use full settings for comparable reference runs. |
| Weather fetch fails | Keep FETCH_NASA_POWER=False or verify internet access, correct dates, API response and missing-value codes. |
| Different ranks or factor signs | Check input files, seed, packages, settings and optimizer stability; factor sign/rotation may differ without changing covariance. |

## 13. GitHub upload instructions

### Browser method

1. Extract the ZIP and open the `sorghum-gxe-fa` folder.
2. Create a new repository in GitHub (suggested name: `sorghum-gxe-fa`). Start private unless the authors/data owners have approved public distribution.
3. Upload the **contents** of the extracted folder, including hidden configuration folders/files. Keep the same directory paths; ensure README.md is at the repository root.
4. Commit the files and verify the rendered README and figures.
5. Confirm the **Actions** integrity workflow completes successfully. If the browser uploader omits hidden files, use Git below.

### Git command method (preferred for directory structure)

```bash
cd sorghum-gxe-fa
git init
git add .
git status
git commit -m "Add reproducible sorghum GxE analysis workflow"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/sorghum-gxe-fa.git
git push -u origin main
```

Replace YOUR-USERNAME and the repository name with the actual repository. Create the destination repository first and authenticate with GitHub. Do not commit virtual environments, credentials, access tokens, private field books, or generated run folders. After uploading, inspect the Actions tab, reference figures and CSV rendering. No remote repository was created by this package.

## 14. Citation, permissions and maintenance

For academic use, cite the source study only after verifying its bibliographic details and authorship, and cite the exact repository URL and commit hash or archived release DOI once available. A suggested software citation format is: “Authorized repository author(s). Sorghum genotype-by-environment analysis workflow (version/commit). Repository URL. Access date.” Do not assign a DOI, author list or software license without confirmation.

The package intentionally omits an open-source license because ownership and permission to redistribute the supplied code, data and figures have not been confirmed. The repository owner should choose an appropriate license and obtain any necessary permissions before public release. Absence of a license does not grant general redistribution or modification rights.

For maintenance, keep the notebook as the single computational source; run the integrity script before commits, preserve the reference snapshot, and write new runs to a separate directory. Report bugs with the Python/library versions, command, seed, run_metadata.json and a minimal authorized data sample. Keep genuine measured trial records separate from simulation examples.

---

**Scope:** Reproducible analytical demonstration and reference simulation archive. No manuscript, publisher proof, external raw field dataset or credentials are included.
