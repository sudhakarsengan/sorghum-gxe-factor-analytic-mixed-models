# Data dictionary and preparation

[Return to repository README](../README.md)

## Data status

All included inputs are from the source notebook's simulation/reference design. The 352 plot records were extracted from its saved plot-data output. The genotype and environment metadata CSVs were exported from its inline scenario metadata. They are not an authenticated measured dataset. When replacing with measured records, document owners, measurement protocols, permissions, units, dates and preprocessing separately.

## Plot input: simulated_plot_yield.csv

| Field | Type | Unit / domain | Requirement |
|---|---|---|---|
| env | string | E1–E12 | Required; must match the notebook environment list. |
| genotype | string | Full genotype name | Required; case and spaces must match genotype metadata, e.g. CSH 13. |
| rep | integer | 1, 2, 3 | Replication/block within environment; repeated blocks across environments are distinct. |
| yield | numeric | kg/ha | Finite and nonnegative grain yield of the plot. |

Unique key: (env, genotype, rep). Every genotype×environment combination needs at least two retained plot observations for the packaged fixed-design path. Entirely missing cells are not supported by the current Stage 2 matrices. The input checker rejects missing values, unknown identifiers, duplicate plot keys and invalid replication numbers. No automatic imputation is performed.

The reference example has 352 rows. E1, E2, E4, E5, E7, E8, E10 and E11 have 29 observations each; E3, E6, E9 and E12 have 30 each. There are 120 genotype×environment combinations in total. The original simulation generated 360 observations and removed eight.

The processed output table plot_data.csv additionally contains:

| Column | Definition |
|---|---|
| location | Location associated with env by metadata join |
| year | Trial year scenario label |
| gi | Zero-based genotype index |
| ej | Zero-based environment index |
| rep_id | Combined environment and replication key, e.g. E1_r1 |

## Genotype metadata

| Column | Definition |
|---|---|
| code | Unique display identifier G1–G10 |
| genotype | Full genotype string used in input and joins |
| type | Hybrid or OPV (open-pollinated variety) |
| maturity_d | Scenario maturity duration in days; descriptive, not a primary model predictor |

The CSV is for inspection and documentation. The notebook defines its own genotype table.

## Environment metadata

Each row maps one environment (site-year combination) to descriptors and covariates.

| Column | Meaning / expected units |
|---|---|
| env | Unique environment ID E1–E12 |
| location | Scenario location label |
| year | Four-digit scenario year |
| lat | Latitude (decimal degrees north) |
| lon | Longitude (decimal degrees east) |
| alt | Altitude (m) |
| soil | Descriptive soil category |
| rain | Seasonal rainfall (mm) |
| tmax | Average daily maximum temperature (°C) |
| tmin | Average daily minimum temperature (°C) |
| flower_rain | Rainfall over defined flowering window (mm) |
| gdd | Growing degree days (°C-days); base 10 °C in helper |
| spei3 | Three-month standardized precipitation evapotranspiration index (dimensionless) |
| ph | Soil pH (dimensionless) |
| soc | Soil organic carbon value; scenario scale only, confirm actual measurement units before replacing |
| tn | Total nitrogen value; scenario scale only, confirm actual measurement units before replacing |
| label | Human-readable short site/year label, e.g. Hyd22 |

The notebook uses the numeric covariates rain, flower_rain, tmax, tmin, gdd, ph, soc, tn and spei3. Latitude, longitude, altitude, soil, location and year support labeling and plot/model design. Covariates must be finite, nonconstant across environments and temporally aligned with each trial. The notebook uses these values inline; editing the CSV exports alone will not change the analysis.

## Replacing scenario covariates

- Use actual crop dates rather than a fixed July–October window or arbitrary flowering date.
- The optional NASA POWER fetch requests daily maximum/minimum temperature and precipitation by date and coordinates. Its weather calculations cover seasonal rain, flowering rain, mean temperatures and GDD, not soil data or SPEI.
- Inspect service responses, missing-data codes, coverage and units before using the results. The helper provides a starting point, not an independently validated extraction.
- Record sources, station/grid resolution, coordinates, acquisition date, crop window and measured/derived distinction.
- Store data with appropriate permission, and avoid including private trial records in public Git history.

## Output units and conventions

- Mean and BLUP yields: kg/ha.
- Variances, covariance and sums of squares: squared yield units (unless stated otherwise).
- SE: kg/ha for yield estimates; variance-component SE uses squared yield units.
- Correlation, heritability, accuracy, WAASBY and p-values: dimensionless.
- CV and communality: percent.
- WAASB and ASV: dependent on score scaling; use comparisons within the same run rather than physical-unit interpretations.
- Rank 1 is best under the specific metric. Lower WAASB, higher BLUP and higher WAASBY are preferred.
- Empty CSV values mean not applicable or unavailable, not zero.
- Full-data FA interpretation and selected-model prediction may differ when a non-FA or FA1 model is selected.
