<p align="center">
  <img src="assets/omiqc_logo_final.svg" alt="OmiQC" width="320"/>
</p>

---

## What is OmiQC?

OmiQC is an open-source framework for quality control in large-scale mass
spectrometry–based omics datasets.

It implements a hierarchical sequence of ten auditable steps: input
standardization, data cleaning, m/z and RT drift correction, feature identity
and integration quality evaluation, missing-value imputation, SERRF batch
correction, ISTD-based normalization and quantification, and composite QC
evaluation and scoring.

Designed as a standalone module, OmiQC fits directly between data acquisition
and downstream analysis. It accepts raw exports from Agilent MassHunter,
mzMine, and Skyline as inputs, and returns a quantified, QC-annotated feature
matrix — including a MetaboAnalyst-compatible export — ready for pathway
analysis, biomarker discovery, and statistical modelling.

At each stage, intermediate outputs and a persistent configuration file are
written alongside results, ensuring every analysis is fully traceable and
reproducible from a single configuration.

The framework is available as a browser-based interface requiring no
programming experience and as a command-line tool for scripted execution.
Both modes apply identical analytical decisions, enabling consistent QC
evaluation across studies and operators.

*The same framework. The same decisions. Independent of how you run it.*

---

## System requirements

| Requirement | Minimum                            | Recommended                                         |
|-------------|------------------------------------|-----------------------------------------------------|
| Operating system | Windows 10, macOS 12, Ubuntu 20.04 | Any modern OS                                       |
| RAM | 8 GB                               | 16 GB (for datasets > 2,000 samples)                |
| Disk space | 1 GB                               | 2.5 GB (large datasets produce large intermediates) |
| Browser | Any modern browser                 | Chrome or Firefox                                   |

No GPU is required. Python and all dependencies are installed
automatically by the setup script described below.

---

## Installation

### Windows — recommended for most users

1. **Download OmiQC**

   Click the green **Code** button on the GitHub page and select
   **Download ZIP**. Extract the ZIP to a folder of your choice,
   for example `C:\Users\YourName\OmiQC`.

2. **Run the setup script — one double-click does everything**

   Open the extracted folder and double-click **`setup.bat`**.

   The script will automatically:
   - Install Python on your machine if it is not already present
     (requires an internet connection; takes 1–2 minutes)
   - Create a self-contained OmiQC environment inside the folder
   - Install all required packages (takes 2–5 minutes)
   - Create an **OmiQC shortcut on your Desktop** with the OmiQC icon
   - Launch OmiQC and open it in your browser

   > **Note:** A black terminal window will appear while setup runs —
   > this is normal. Do not close it.

3. **From now on — just double-click the Desktop icon**

   Every subsequent launch: double-click the **OmiQC** icon on your
   Desktop. Your browser will open at http://localhost:8501.

---

### Mac / Linux

1. **Download OmiQC**

   Clone the repository or download and extract the ZIP from GitHub:

```bash
   git clone https://github.com/JoseBozelli/omiqc.git
   cd omiqc
```

2. **Install Python 3.9 or later** (if not already installed)

   Download from https://www.python.org/downloads/ and run the
   installer. On Mac, you can also use Homebrew: `brew install python`.

3. **Run the setup script**

   Open Terminal, navigate to the OmiQC folder, and run:

```bash
   bash setup.sh
```

   The script installs all packages and launches OmiQC automatically.

4. **Subsequent launches**

```bash
   bash run_app.sh
```

   Then open http://localhost:8501 in your browser.

---

### Command-line interface (advanced users)

After completing setup, edit `config.yaml` to point to your data
files, then run:

```bash
# Windows
run_pipeline.bat

# Mac / Linux
bash run_pipeline.sh
```

Results are written to `output/[run_label]/`.

#### Releasing a new version

For maintainers: to publish a new release to GitHub, run:
```bash
# Mac / Linux
bash release.sh v1.0.1

# Windows
release.bat v1.0.1
```

This pushes a single clean commit to GitHub main and creates
a version tag. Your full local commit history on master is
never pushed. Always use the release script — never push
master to main directly.

---

### Docker (server / institutional deployment)

See [docs/DOCKER.md](docs/DOCKER.md) for full instructions.

```bash
docker compose up --build
```

Open http://localhost:8501 in your browser.

---

## Input files

The files required depend on the input mode (see [Input modes](#input-modes)
below). See `example_data/` for template files.

### Required files

| File | Format | Needed in mode | Description |
|------|--------|----------------|-------------|
| Feature table (measured data) | CSV (one per batch) | `auto`, `manifest` | Raw export. MassHunter wide format (two-row header) or flat CSV with `feature\|metric` column names. |
| Sample metadata (`example_metadata.csv`) | CSV | When metadata columns absent from data | Structural metadata: `sample_name`, `batch`, `type`, `injection_order`. Not needed if these columns are already present in your measured data files. |
| Targets | CSV or XLSX | all modes | Feature reference list. Row 1 = headers; Row 2 = description (skipped); Row 3+ = data. |
| Batch manifest | CSV | `manifest` only | Maps each batch label to its data file. Required columns: `batch`, `file_path`. |

### Optional files

| File | Format | Description |
|------|--------|-------------|
| Annotation metadata (`example_annotation_metadata.csv`) | CSV | Per-feature annotations (lipid class, adduct, etc.). Merged into output tables. |
| Name aliases | CSV | Maps raw feature names to canonical names. Use an empty two-column CSV if no aliases are needed. |

> **Note:** See `example_data/` for template files illustrating each format.

### Targets file — required columns

| Column | Description |
|--------|-------------|
| `feature_name` (or `lipid_name_sum`) | Unique feature identifier matching names in your data files |
| `theoretical_mz` | Expected m/z value |
| `rt_target_min` | Expected retention time (minutes) |
| `is_internal_standard` | TRUE or FALSE — marks internal standard rows |
| `normalized_to_istd_id` | Internal standard used for normalisation (name) |

### Required measurements per feature

OmiQC requires these measurements per feature per injection.
Column names are matched case-insensitively against common
vendor aliases automatically.

| Measurement | Accepted column names | Required for |
|-------------|----------------------|--------------|
| Peak area | `Area`, `Peak Area`, `Response` | Steps 7–10 |
| m/z value | `MZ`, `M/Z`, `Mass` | Steps 3, 5 |
| Retention time | `RT`, `Retention Time` | Steps 4, 5 |
| Peak width (FWHM) | `FWHM`, `Peak Width at Half Max` | Step 6 |
| Peak symmetry | `Symmetry`, `Tailing Factor` | Step 6 |

### Data structure

OmiQC expects **one row per injection** with features as columns,
using pipe-delimited `feature|metric` column names (for example, `PC 34:1|Area`, `PC 34:1|MZ`). Each feature appears once per metric, not once per row:

```
name,   batch, type,   injection_order, PC 34:1|Area, PC 34:1|MZ, ...
QC,     B01,   QC,     1,               123456,       760.59,     ...
S001,   B01,   Sample, 2,               118234,       760.59,     ...
```

> **Note on column names:** The sample identifier column can be
> named `name`, `sample_name`, `sample_id`, or `sample` —
> OmiQC recognises all of these automatically. Similarly,
> `batch`, `type`, and `injection_order` accept common
> vendor aliases. If OmiQC cannot detect your column structure,
> check the column names against the templates in
> `example_data/`.

**Common issues:**

- Features in rows, samples in columns — OmiQC expects the reverse.
  Transpose before importing.
- All batches in one file — OmiQC requires one file per batch, unless you are using concatenated mode (a single pre-merged file with batch and metadata columns included).
- Missing FWHM or Symmetry columns — Step 6 (Integration QC) will
  be skipped but all other steps will run.

> **Note on blanks and solvents:** Do not exclude blanks or
> solvent injections from your measured data files before
> uploading. OmiQC's Step 2 removes them automatically based
> on the names listed in `step2.exclusion_names` in
> `config.yaml`. Uploading them is harmless; they will be
> excluded before any analysis begins.

### Data source compatibility

| Source | Format | Notes |
|--------|--------|-------|
| Agilent MassHunter | `masshunter_wide` | Two-row header read automatically |
| Any vendor flat CSV | `flat_csv` | Must follow `feature\|metric` convention |
| mzMine v2/v3 | Requires reshape | Use `tools/convert_mzmine.py`; column names vary by version — verify before use |
| Skyline | Requires reshape | Use `tools/convert_skyline.py`; export must include Area, RT, FWHM, Symmetry columns |
| XCMS (R) | Requires reshape | Long format → wide format conversion needed |
| Other tools | Any | One row per injection, one file per batch, metadata columns first |

---

## Configuration

All pipeline behaviour is controlled by `config.yaml`.
Threshold parameters that use IQR or MAD multipliers are set
to their 99% confidence interval equivalents by default.

| Multiplier | Value | Approx. CI | Usage |
|------------|-------|------------|-------|
| IQR | 1.5 | ~95% | Tukey default |
| IQR | 2.0 | ~99% | **OmiQC default** (steps 3, 4) |
| MAD | 3.0 | ~95% | — |
| MAD | 4.0 | ~99% | **OmiQC default** (step 10) |

Reference tables for additional CI levels are provided as comments
in `config.yaml` adjacent to the relevant parameters.
The OmiQC interface exposes the most commonly changed parameters
interactively. Advanced users can edit `config.yaml` directly —
every key is annotated with comments in the file.

The table below documents every user-relevant key, grouped by step.

---

### Global settings

| Key | Default | Description |
|-----|---------|-------------|
| `run.name` | `"example_run"` | Label appended to the output directory name |
| `run.output_root` | `"output"` | Directory where run folders are created |
| `run.keep_intermediates` | `false` | Retain intermediate data tables between steps (~560 MB per run if enabled) |
| `output_format` | `["png","pdf"]` | File formats for dashboard figures |
| `save_individual_panels` | `false` | Save each dashboard panel as a separate file in `diagnostic/panels/` |
| `random_state` | `42` | Global random seed for all stochastic steps — report this value in your methods section |
| `omics_settings.omics_type` | `"lipidomics"` | Omics type: `lipidomics`, `metabolomics`, or `proteomics` |
| `omics_settings.feature_class_column` | `"LipidClass"` | Column in targets file used to group features by class in plots; set to `null` to disable |

---

### Paths

| Key | Default | Description |
|-----|---------|-------------|
| `paths.input_dir` | `"example_data"` | Directory containing batch data files |
| `paths.batch_manifest` | `"example_data/batch_manifest.csv"` | Path to batch manifest CSV |
| `paths.targets_file` | `"example_data/targets.csv"` | Path to targets file |
| `paths.name_aliases` | `"example_data/name_aliases.csv"` | Path to name aliases file; set to `""` to skip |
| `paths.sample_metadata` | `null` | Path to optional sample metadata file |

---

### File format

| Key | Default | Description |
|-----|---------|-------------|
| `file_format.extracted_type` | `"auto"` | File format: `auto` (recommended), `masshunter_wide`, or `flat_csv` |

---

### Input modes

OmiQC supports three input modes, set via `input_mode` in `config.yaml`:

| Mode | Description |
|------|-------------|
| `auto` | Default. Detects required files automatically by reading column structure of the measured data. |
| `manifest` | Multi-batch CSVs listed in a batch manifest file. |
| `concatenated` | Single pre-merged feature table with inline metadata columns. |

Set `input_mode` in `config.yaml` to override autodetection.

### Canonical metadata schema

All modes produce a sample metadata table with these columns:

| Column | Required | Notes |
|--------|----------|-------|
| `sample_name` | Required | Unique injection identifier |
| `batch` | Required | Batch label (e.g. `B01`) |
| `type` | Required | `sample`, `QC`, or `blank` |
| `injection_order` | Inferred if absent | Sequential integer; auto-assigned from row order when not provided |

---

### Step 1 — Input canonicalization

| Key | Default | Description |
|-----|---------|-------------|
| `input_mode` | `"auto"` | Input mode: `auto` (detects from files), `manifest`, or `concatenated` |
| `step1_canonicalize_inputs.batch_column` | `"batch"` | Column name for batch identifier in metadata |
| `step1_canonicalize_inputs.injection_order_column` | `"injection_order"` | Column name for injection order in metadata |
| `step1_canonicalize_inputs.metadata_match_threshold` | `0.8` | Minimum fraction of samples matched to metadata |

| Key | Default | Description |
|-----|---------|-------------|
| `step1_canonicalize_inputs.drop_leading_cols` | `2` | Leading columns to drop before the feature header — MassHunter wide exports typically have 2 |
| `step1_canonicalize_inputs.header_rows` | `2` | Number of header rows — MassHunter: 2; flat CSV: 1 |
| `step1_canonicalize_inputs.extracted_glob` | `"*.csv"` | Glob pattern for discovering batch files in `input_dir` |

---

### Step 2 — Data cleaning

| Key | Default | Description |
|-----|---------|-------------|
| `step2.feature_missingness_threshold` | `0.30` | Remove features missing in more than this fraction of samples |
| `step2.istd_missingness_threshold` | `0.30` | Remove internal standards missing in more than this fraction of samples |
| `step2.qc_name_pattern` | `"QC"` | String identifying QC samples in the sample type column |
| `step2.sample_type_label` | `"Sample"` | String identifying study samples |
| `step2.exclusion_names` | *(list)* | Sample names to exclude entirely (blanks, solvents, calibrants) |
| `step2.retained_metrics` | *(list)* | Measurement metrics to keep in the master table |

---

### Step 3 — m/z correction

| Key | Default | Description |
|-----|---------|-------------|
| `step3.iqr_multiplier` | `2.0` | IQR multiplier for flagging m/z outlier batches |
| `step3.n_nearest_istds` | `2` | Number of nearest ISTDs used for local LOESS anchoring |
| `step3.min_points_per_istd` | `10` | Minimum data points required per ISTD to fit a LOESS model |
| `step3.plot_target_ppm` | `10` | Reference line shown on m/z drift plots (ppm) |
| `step3.plot_feature_best` | `null` | Override auto-selection of best feature for plots |
| `step3.plot_feature_worst` | `null` | Override auto-selection of worst feature for plots |

---

### Step 4 — RT correction

| Key | Default | Description |
|-----|---------|-------------|
| `step4.iqr_multiplier` | `2.0` | IQR multiplier for flagging RT outlier batches |
| `step4.min_qc_per_batch` | `2` | Minimum QC samples required per batch to fit a correction model |
| `step4.plot_feature_best` | `null` | Override auto-selection of best feature for plots |
| `step4.plot_feature_worst` | `null` | Override auto-selection of worst feature for plots |

---

### Step 5 — Feature identity QC

| Key | Default | Description |
|-----|---------|-------------|
| `step5.confidence_level` | `0.99` | Confidence level for the Mahalanobis outlier detection ellipse |
| `step5.mz_fixed_ppm` | `10.0` | Maximum m/z error threshold (ppm); adaptive per feature but never exceeds this value |
| `step5.rt_qc_percentile` | `99.0` | Percentile of all-injection RT deviations used as the per-feature flagging threshold |
| `step5.rt_dev_floor` | `0.05` | Minimum RT deviation threshold (minutes) — prevents sub-noise thresholds on very stable features |
| `step5.max_pct_flagged` | `30.0` | Flag a sample when this percentage of its features carry any identity flag |
| `step5.qc_only_fit` | `false` | Fit Mahalanobis covariance on QC samples only |
| `step5.covariance_method` | `"robust"` | Covariance estimator: `robust` (MinCovDet robust estimator, recommended — resistant to outliers) or `classic` (standard covariance) |
| `step5.worst_n_features` | `0` | Label this many worst features in dashboard panel b (0 = use z-score threshold instead) |
| `step5.worst_z_threshold` | `-2.0` | Label features below this z-score in dashboard panel b |
| `step5.plot_feature_best` | `null` | Override auto-selection of best feature for plots |
| `step5.plot_feature_worst` | `null` | Override auto-selection of worst feature for plots |

---

### Step 6 — Integration QC

| Key | Default | Description |
|-----|---------|-------------|
| `step6.confidence_level` | `0.99` | Confidence level for the Mahalanobis outlier detection ellipse |
| `step6.fwhm_qc_percentile` | `99.0` | Percentile of all-injection FWHM deviations used as the per-feature flagging threshold |
| `step6.fwhm_dev_floor` | `0.001` | Minimum FWHM deviation threshold |
| `step6.sym_qc_percentile` | `99.0` | Percentile of all-injection symmetry deviations used as the per-feature flagging threshold |
| `step6.sym_dev_floor` | `0.001` | Minimum symmetry deviation threshold |
| `step6.max_pct_flagged` | `30.0` | Flag a sample when this percentage of its features carry any integration flag |
| `step6.qc_only_fit` | `false` | Fit Mahalanobis covariance on QC samples only |
| `step6.covariance_method` | `"robust"` | Covariance estimator: `robust` (MinCovDet robust estimator, recommended — resistant to outliers) or `classic` (standard covariance) |
| `step6.worst_n_features` | `0` | Label this many worst features in dashboard panel b (0 = use z-score threshold instead) |
| `step6.worst_z_threshold` | `-2.0` | Label features below this z-score in dashboard panel b |
| `step6.plot_feature_best` | `null` | Override auto-selection of best feature for plots |
| `step6.plot_feature_worst` | `null` | Override auto-selection of worst feature for plots |

---

### Step 7 — Imputation

| Key | Default | Description |
|-----|---------|-------------|
| `step7.k_neighbors` | `5` | Number of nearest neighbours for KNN imputation |
| `step7.max_missingness_allowed` | `0.30` | Skip imputation for features missing in more than this fraction of samples |
| `step7.min_neighbors_required` | `2` | Minimum neighbours required; falls back to batch median if not met |

---

### Step 8 — Batch correction (SERRF)

| Key | Default | Description |
|-----|---------|-------------|
| `step8.correction_target` | `"area_imputed"` | Column type to correct: `area_imputed` or `istd_ratio_imputed` |
| `step8.serrf_params.n_estimators` | `800` | Number of trees in the SERRF random forest — higher is more accurate but slower |
| `step8.serrf_params.max_depth` | `10` | Maximum tree depth |
| `step8.serrf_params.min_samples_leaf` | `8` | Minimum samples per leaf node |
| `step8.serrf_params.max_features` | `0.5` | Fraction of features considered at each split |
| `step8.serrf_params.max_samples` | `0.8` | Fraction of samples used to train each tree |
| `step8.oob_r2_threshold` | `0.05` | Features with out-of-bag R² (a measure of model fit on held-out data; 0 = no fit, 1 = perfect) below this threshold fall back to median polish correction |
| `step8.feature_selection_method` | `"all"` | Predictor set for the random forest: `all` features or `correlated` only |
| `step8.cvrsd_fast_mode` | `false` | Use fast approximate cvRSD — for exploratory runs only, not final analyses |
| `step8.cvrsd_n_folds` | `5` | Cross-validation folds for paper-faithful cvRSD (range 3–5; ignored in fast mode) |
| `step8.residual_drift_abs_rho_max` | `0.15` | Spearman ρ threshold for residual drift detection after SERRF |
| `step8.correction_factor_min` | `0.2` | Lower bound on per-sample correction factors |
| `step8.correction_factor_max` | `5.0` | Upper bound on per-sample correction factors |
| `step8.reproducibility_thresholds.excellent` | `15` | cvRSD% < 15 → Excellent |
| `step8.reproducibility_thresholds.acceptable` | `25` | cvRSD% 15–25 → Acceptable |
| `step8.reproducibility_thresholds.caution` | `30` | cvRSD% 25–30 → Caution; ≥ 30 → Poor |

---

### Step 9 — Quantification

| Key | Default | Description |
|-----|---------|-------------|
| `step9.istd_concentration_column` | `"istd_concentration"` | Column in targets file containing ISTD concentrations |
| `step9.concentration_units` | `""` | Units label applied to concentration output columns |

---

### Step 10 — QC scoring

| Key | Default | Description |
|-----|---------|-------------|
| `step10.dimension_weights.identity_quality` | `0.30` | Weight of feature identity score (m/z + RT quality) in composite score |
| `step10.dimension_weights.integration_quality` | `0.30` | Weight of integration quality score (FWHM + symmetry) in composite score |
| `step10.dimension_weights.reproducibility` | `0.40` | Weight of reproducibility score (robust QC CV%) in composite score |
| `step10.identity_z_thresholds.excellent` | `-2.0` | Negated z-score ≤ −2 → score 100 |
| `step10.identity_z_thresholds.acceptable` | `0.0` | Negated z-score ≤ 0 → score 75 |
| `step10.identity_z_thresholds.caution` | `2.0` | Negated z-score ≤ +2 → score 50 |
| `step10.identity_z_thresholds.poor` | `4.0` | Negated z-score > +4 → score 0 |
| `step10.integration_z_thresholds.*` | *(same as above)* | Same four thresholds applied to integration quality dimension |
| `step10.reproducibility_thresholds.excellent` | `15.0` | Robust CV% < 15 → score 100 |
| `step10.reproducibility_thresholds.acceptable` | `20.0` | Robust CV% 15–20 → score 75 |
| `step10.reproducibility_thresholds.caution` | `30.0` | Robust CV% 20–30 → score 50 |
| `step10.reproducibility_thresholds.poor` | `40.0` | Robust CV% ≥ 40 → score 0 |
| `step10.qc_outlier_mad_multiplier` | `4.0` | MAD multiplier for QC outlier removal before robust CV% calculation |
| `step10.tier_boundaries.keep` | `70` | Composite score ≥ 70 → Keep |
| `step10.tier_boundaries.flag` | `40` | Composite score 40–69 → Flag |
| `step10.sample_thresholds.p_istd_discard` | `0.30` | ISTD missingness ≥ 30% → Discard sample |
| `step10.sample_thresholds.p_poor_flag` | `0.30` | Poor feature rate ≥ 30% → Flag sample |
| `step10.generate_excel` | `true` | Generate the 5-sheet QC summary Excel workbook |
| `step10.output_detailed_scores` | `true` | Write per-dimension scores to `feature_qc_scores_detailed.csv` |
| `step10.metaboanalyst_export.enabled` | `false` | Export a MetaboAnalyst-compatible CSV from step 10 |
| `step10.metaboanalyst_export.output_file` | `"metaboanalyst_input.csv"` | Filename for the MetaboAnalyst export |
| `step10.metaboanalyst_export.group_column` | `"type"` | Column used as the sample grouping label in the MetaboAnalyst export |
| `step10.metaboanalyst_export.metric` | `"ISTD response ratio"` | Metric exported per feature: `ISTD response ratio`, `Concentration` (requires ISTD concentrations in targets), or `Corrected area` (Step 8 fallback) |
| `step10.metaboanalyst_export.feature_tiers` | `"Keep + Flag"` | Feature tiers to include: `Keep only`, `Keep + Flag`, or `All` |
| `step10.metaboanalyst_export.sample_tiers` | `"Keep + Flag"` | Sample tiers to include: `Keep only`, `Keep + Flag`, or `All` |

---

## Running the pipeline

### Data Conversion (optional)

If your data comes from mzMine or Skyline, use the
**Data Conversion** tab before running the pipeline.
This tab reshapes your export into the flat CSV format
OmiQC requires and automatically prepares the batch
manifest and name aliases files.

You will need a sample metadata CSV with four columns:
`sample_name`, `batch`, `type`, `injection_order`.
A template is available for download within the tab.

After conversion, go to the **Run Pipeline** tab —
the converted files are already loaded. Upload your
Targets file and click **Run OmiQC**.

Users with MassHunter or flat CSV data can skip this
tab entirely.

The same conversion is available from the command line:

```bash
python tools/convert_mzmine.py <mzmine.csv> <metadata.csv> [output_dir]
python tools/convert_skyline.py <skyline.csv> <metadata.csv> [output_dir]
```

The CLI and Streamlit conversions are equivalent entry points.

### Streamlit interface (recommended)

1. Launch OmiQC — double-click the **OmiQC** Desktop icon (Windows),
   or run `bash run_app.sh` in Terminal (Mac/Linux).
2. Open http://localhost:8501 if the browser does not open automatically.
3. Go to the **Run Pipeline** tab.
4. Upload your input files.
5. Set your QC sample label, omics type, and run label.
6. Click **Run OmiQC**.
7. Progress is shown step by step. Results appear in the **Results**
   tab when complete.

### Command-line interface

Edit `config.yaml` to set your file paths and parameters, then:

```bash
# Windows
run_pipeline.bat

# Mac / Linux
bash run_pipeline.sh
```

Output is written to `output/[timestamp]_[run_label]/`.

#### Input validation

By default, the CLI runs input validation before pipeline execution.
Validation checks include:

- Feature table file exists and is readable as CSV
- Sample metadata file exists (unless metadata columns — `sample_name`, `batch`, `type` — are already present in the measured data files)
- Metadata contains required columns: `sample_name`, `batch`, `type`
- Batch manifest exists (in `manifest` mode)
- No duplicate `sample_name` values in metadata

Use `--no-validate` to skip validation (not recommended for first runs):

```bash
python -m qc_pipeline.run_pipeline --config config.yaml --no-validate
```

### Docker

```bash
docker compose up --build   # first run (builds image, ~3–5 min)
docker compose up           # subsequent runs
```

See [docs/DOCKER.md](docs/DOCKER.md) for full details including
volume mounts and desktop launcher setup.

---

## Understanding outputs

Each run creates a timestamped directory under `output/`:

```
output/[timestamp]_[run_label]/
├── config_used.yaml          exact config used for this run
├── results/                  final data tables
├── plots/                    7 composite dashboards (PNG + PDF)
├── diagnostic/               intermediate metrics and manifests
└── logs/
    └── pipeline.log          full run log
```

### Key output files

| File | Description                                             |
|------|---------------------------------------------------------|
| `results/data_corrected.csv` | Batch-corrected feature matrix (SERRF output)           |
| `results/data_quantified.csv` | Quantified feature matrix (ISTD-normalized)             |
| `results/sample_metadata.csv` | Per-sample metadata with upstream QC flags              |
| `results/feature_quality_mz_rt.csv` | Per-feature m/z and RT quality metrics from step 5      |
| `results/feature_quality_integration.csv` | Per-feature integration quality metrics from step 6     |
| `results/qc_summary.xlsx` | 5-sheet Excel workbook with all QC results and verdicts |
| `results/metaboanalyst_input.csv` | MetaboAnalyst-compatible export (features × samples with Label row) — written when enabled in Step 10 |

### Dashboard figures

| File | Step | What it shows |
|------|------|---------------|
| `03_mz_correction.png/pdf` | 3 | m/z drift before and after LOESS correction per batch |
| `04_rt_correction.png/pdf` | 4 | RT drift before and after correction per batch |
| `05_feature_identity_qc.png/pdf` | 5 | m/z and RT deviation distributions; Mahalanobis scores |
| `06_feature_integration_qc.png/pdf` | 6 | FWHM and symmetry distributions; integration outliers |
| `08_batch_correction.png/pdf` | 8 | Batch effect before and after SERRF; injection order drift |
| `09_quantification.png/pdf` | 9 | ISTD CV%; concentration distributions by lipid class |
| `10_final_qc_summary.png/pdf` | 10 | Composite score distributions; Keep/Flag/Discard breakdown |

### Interpreting Keep / Flag / Discard

| Tier | Score | Meaning |
|------|-------|---------|
| **Keep** | ≥ 70 | Feature meets all quality thresholds — include in analysis |
| **Flag** | 40–69 | Feature shows one or more quality concerns — include with caution and report |
| **Discard** | < 40 | Feature fails quality thresholds — exclude before statistical analysis |

Sample verdicts are assigned independently via a decision tree based
on ISTD missingness and the fraction of flagged features.

---

## Performance

| Dataset                     | Samples | Features | Batches | Total time |
|-----------------------------|---------|----------|---------|------------|
| Example data                | 1,500 | 140 | 15 | ~62 min |
| Large-scale lipidomics data | ~5,000 | 160 | 26 | ~2 h 24 min |

Both measured via Streamlit interface on a modern laptop.
Step 8 (SERRF batch correction) dominates in both cases.

Reducing `cvrsd_n_folds` from 5 to 3 in the Configuration tab cuts
step 8 time by ~40%. For datasets below ~500 samples, the full
pipeline typically completes in under 10 minutes. Peak RAM usage is
approximately 4–6 GB for the larger dataset above.

---

## How it works

<details>
<summary>Click to expand step-by-step descriptions</summary>

**Step 1 — Input canonicalization**
Reads measured data files and determines what additional files are
needed by inspecting column structure — no manual mode selection
required. Validates feature names against the targets file, applies
name aliases, and produces a single canonical wide-format feature
matrix with columns: sample_name, batch, type, and injection_order.

**Step 2 — Data cleaning**
Removes excluded injections (blanks, solvents, calibrants),
reclassifies sample types, applies zero-out rules for missing
area values, and filters features and internal standards by
missingness threshold.

**Step 3 — m/z correction**
Corrects systematic mass accuracy drift across batches using
ISTD-anchored LOESS smoothing weighted by m/z proximity.
Per-feature fallback models are fitted where global correction
is insufficient.

**Step 4 — RT correction**
Corrects retention time drift per batch using QC-sample-anchored
LOESS smoothing with global median alignment across batches.

**Step 5 — Feature identity QC**
Scores each feature's identity quality using batch-centred m/z
accuracy and RT precision. Bivariate Mahalanobis distance
(MinCovDet robust estimator) identifies outlier injections.
Composite z-scores per feature feed Step 10 scoring.

**Step 6 — Integration QC**
Scores chromatographic peak shape quality using batch-centred
FWHM and symmetry deviations. Same Mahalanobis framework as
Step 5. Composite z-scores per feature feed Step 10 scoring.

**Step 7 — Imputation**
Fills missing peak areas using K-nearest-neighbour imputation
in log-transformed space, with per-batch distance computation
and inverse-distance weighted mean. Batch median fallback for
features with insufficient neighbours.

**Step 8 — Batch correction**
Applies SERRF (Signal-to-Ratio Random Forest) batch correction
(Fan et al. 2019, Anal. Chem.). A random forest model trained
on QC samples corrects signal drift for each feature. Quality
is assessed by cross-validated RSD (cvRSD) using 80/20
QC sample splits across configurable folds.

**Step 9 — Quantification**
Computes ISTD response ratios (analyte area / ISTD area) and
calculates final concentrations where ISTD concentrations are
provided. Generates a four-panel quantification dashboard.

**Step 10 — QC scoring**
Assigns composite QC scores (0–100) to every feature by
combining three dimensions: identity quality (Step 5 z-score),
integration quality (Step 6 z-score), and reproducibility
(outlier-robust CV% of QC ISTD ratios). Features are assigned
Keep (≥70), Flag (40–69), or Discard (<40) verdicts. Samples
are assigned verdicts via a decision tree based on ISTD
missingness and flagged feature rate. Step 10 can optionally
export a MetaboAnalyst-compatible CSV (features × samples with
a Label row) for downstream statistical analysis.

</details>

---

## Troubleshooting

**setup.bat opens a black window and closes immediately**

Right-click `setup.bat` and select **Run as administrator**. If the
issue persists, open Command Prompt, navigate to the OmiQC folder,
and type `setup.bat` to see the error message.

**Step 2 crashes with `KeyError: 'name'`**

The input format was not detected correctly. Set
`file_format.extracted_type: masshunter_wide` in `config.yaml`.

**"No target features matched" warnings**

Feature names in some batch files do not match the targets file. Check
that lipid names match either the `feature_name` column in your targets
file or an alias entry in your name_aliases file.

**Step 8 is very slow or runs out of memory**

Reduce `step8.serrf_params.n_estimators` to 400 and/or set
`step8.cvrsd_n_folds: 3`. For datasets above 5,000 samples, 16 GB RAM
is strongly recommended.

**Windows encoding errors in the CLI**

Use `run_pipeline.bat` rather than calling Python directly — the
launcher sets `PYTHONIOENCODING=utf-8` automatically.

**Streamlit does not open in the browser**

Navigate manually to http://localhost:8501. If port 8501 is already in
use, change the port in `.streamlit/config.toml`.

**`pip install` fails on a managed university machine**

Try `pip install --user -r requirements.txt`. If your institution
restricts package installation, use the Docker installation path
described in [docs/DOCKER.md](docs/DOCKER.md).

---

## Citation

If you use OmiQC in your research, please cite:

> [Manuscript in preparation]

---

## License

[To be confirmed]
