# OmiQC Streamlit Guide

## Overview

The OmiQC Streamlit interface is a browser-based application that lets
you run the full ten-step QC pipeline without writing any code. It runs
locally on your computer — your data never leaves your machine.

OmiQC slots directly into mass spectrometry-based omics workflows:
it accepts raw exports from Agilent MassHunter, mzMine, and Skyline,
and returns a quantified, QC-annotated feature matrix ready for pathway
analysis, biomarker discovery, and statistical modelling in MetaboAnalyst
and similar tools.

Both the Streamlit interface and the command-line launcher apply
identical analytical decisions, so results are fully reproducible
regardless of how you run OmiQC.

---

## Launching OmiQC

### Windows

Double-click the **OmiQC** shortcut on your Desktop. Your browser will
open automatically at http://localhost:8501.

The Desktop shortcut is created automatically when you run `setup.bat`
for the first time. If the shortcut is missing, open File Explorer,
navigate to your OmiQC folder, and double-click `setup.bat` to recreate
it.

If the browser does not open automatically, navigate manually to
http://localhost:8501.

### macOS and Linux

Open Terminal, navigate to your OmiQC folder, and run:
```bash
bash run_app.sh
```

Then open http://localhost:8501 in your browser.

### Changing the port

If port 8501 is already in use, edit `.streamlit/config.toml` and add:
```toml
[server]
port = 8502
```

Then relaunch OmiQC.

---

## The interface at a glance

OmiQC has seven tabs across the top of the page:

| Tab | What it does |
|-----|-------------|
| About | Overview, pipeline summary, citation |
| Data Conversion | Convert mzMine or Skyline exports |
| Run Pipeline | Upload files and run the pipeline |
| Configuration | Adjust pipeline parameters per step |
| Results | Browse and download outputs |
| Help | Input format reference and FAQ |
| Documentation | This guide |

For most users, the workflow is:
**Data Conversion** (if needed) → **Run Pipeline** → **Results**

---

## Step-by-step: running OmiQC for the first time

### 1. Prepare your files

You need at minimum:

- **Measured data** — one CSV file per acquisition batch, from
  MassHunter, mzMine (after conversion), or Skyline (after conversion)
- **Targets file** — feature reference list (.csv or .xlsx)

OmiQC detects automatically whether you also need:

- **Sample metadata** — required if your measured data files do not
  contain sample name, batch, and type columns
- **Batch manifest** — required if your measured data files do not
  contain a batch column

See the **Help** tab for template files and column requirements.

### 2. Convert your data (mzMine or Skyline users only)

If your data comes from mzMine or Skyline, go to the
**Data Conversion** tab first:

1. Select your data source (mzMine or Skyline).
2. Download the sample metadata template, fill it in, and save it.
3. Upload your instrument export CSV and your completed metadata CSV.
4. Adjust column mapping if needed.
5. Click **Convert**.

On success, your converted files are loaded into the Run Pipeline tab
automatically. Skip to step 4 below.

If your data comes from Agilent MassHunter or is already in flat CSV
format, skip this tab entirely.

### 3. Upload files in Run Pipeline

Go to the **Run Pipeline** tab. Under **Input files**:

1. Upload your measured data CSV files. OmiQC reads the column
   structure of the first file to determine whether a separate
   metadata file or batch manifest is also needed.
2. OmiQC reads the file structure and shows whether a metadata file
   or batch manifest is needed. Required fields are labelled
   **(required)**; fields that are not needed based on your data
   are labelled **(not needed — detected in data)**.
3. Upload any required files that are flagged.
4. Upload your Targets file.

### 4. Review required settings

Under **Required settings**, set:

- **Omics type** — lipidomics, metabolomics, or proteomics
- **QC sample label** — the exact string used for QC samples
  in your data (default: QC)
- **Feature class column** — column in your targets file used
  to group features by class (default: LipidClass)
- **Run label** — a short name for this run, appended to the
  output folder name

Sensible defaults are provided. For most datasets you only need to
confirm the QC sample label matches your data.

### 5. Run the pipeline

Click **Run OmiQC**. The button is disabled until all required files
are uploaded. Progress is shown in real time, one step at a time.

If a step fails, the error message and last 50 log lines are shown
inline. The full log is available in the Results tab.

### 6. Review results

Go to the **Results** tab. You will see:

- Keep / Flag / Discard counts for features and samples
- All seven composite dashboard figures, expandable inline
- A download button for the full results ZIP, containing all
  output files in the same directory structure as
  `output/[timestamp]_[run_label]/`

---

## Adjusting pipeline parameters

The **Configuration** tab lets you change any pipeline parameter
without editing config.yaml directly. Settings are grouped by step
in expandable sections.

Changes apply to the next run only. To save your settings permanently,
click **Download config.yaml** at the bottom of the Configuration tab
and place the file in your OmiQC folder, replacing the existing one.

To restore all settings to their defaults, reload the page.

### Key parameters to know

**Step 2 — Sample exclusion patterns**
Substrings matched against sample names to identify injections that
should be excluded before analysis (blanks, solvents, calibrants).
Edit the list directly — one pattern per line. Add or remove lines to customise.

**Steps 3 and 4 — IQR multiplier**
Controls how strictly m/z and RT drift is flagged. Higher values are
more permissive. OmiQC default is 2.0 (≈99% CI).

**Step 10 — Tier boundaries**
Sets the composite score thresholds for Keep (≥70), Flag (40–69),
and Discard (<40) verdicts. Adjust if your dataset has unusually high
or low baseline variability.

**Step 10 — MetaboAnalyst export**
When enabled, OmiQC writes a MetaboAnalyst-compatible CSV
(metaboanalyst_input.csv) to the results folder alongside other
outputs. Configure which feature tiers and sample tiers to include
(Keep only / Keep + Flag / All), and which metadata column to use
as the group label (default: type).

---

## IQR and MAD multiplier reference

| Multiplier | Value | Approx. CI | OmiQC default |
|------------|-------|------------|---------------|
| IQR | 2.0 | ~99% | **Yes** (steps 3, 4) |
| MAD | 4.0 | ~99% | **Yes** (step 10) |

---

## Validation and error callouts

OmiQC checks your input files before each run. If required
files are missing or contain errors, a red callout appears
above the Run OmiQC button listing each issue. The button
is disabled until all errors are resolved.

Warnings (such as missing optional annotation metadata) appear
as yellow callouts but do not block the run.

To skip validation from the CLI (not recommended for first
runs), use `--no-validate`.

---

## Stop button behaviour

The Stop button sets a flag that is checked between steps. The
pipeline finishes the current step before halting — it does not
interrupt a running step mid-execution.

Partial outputs up to the last completed step are preserved in the
run directory and can be inspected in the Results tab.

Step 8 (SERRF batch correction) is the longest step. If you click
Stop during Step 8, the pipeline will not halt until Step 8 finishes.

---

## Troubleshooting

**The Run OmiQC button is disabled**
One or more required files are missing. OmiQC reads the
structure of your measured data to determine what is needed.
File upload slots labelled **(required)** must be filled
before the button becomes active.

**Batch column not detected — upload a batch manifest**
OmiQC could not find a batch column in your measured data.
Upload a batch manifest file (columns: `batch`, `file_path`)
to assign batch labels. If your files already contain a batch
column, check that it is named `batch`, `batch_id`, or
`batch_label`.

**Metadata columns not detected — upload a metadata file**
OmiQC could not find sample name, batch, and type columns in
your measured data. Upload a sample metadata CSV with columns
`sample_name`, `batch`, `type`, and optionally
`injection_order`. A template is available in the Help tab.

**Step 2 crashes with KeyError: 'name'**
Set `file_format.extracted_type: masshunter_wide` in
`config.yaml`. This tells OmiQC to read the two-row
MassHunter header format.

**Step 8 is very slow**
Reduce `cvrsd_n_folds` from 5 to 3 in the Configuration tab —
this cuts Step 8 runtime by approximately 40%. For datasets
above 5,000 samples, 16 GB RAM is strongly recommended.

**Streamlit does not open in the browser**
Navigate manually to http://localhost:8501. If the port is
already in use, see *Changing the port* above.

**setup.bat closes immediately on Windows**
Right-click `setup.bat` and select **Run as administrator**.
If the issue persists, open Command Prompt, navigate to your
OmiQC folder, and type `setup.bat` to see the error message.

---

## Output files reference

All outputs are written to `output/[timestamp]_[run_label]/`.

| File | Description |
|------|-------------|
| `results/data_corrected.csv` | Batch-corrected feature matrix |
| `results/data_quantified.csv` | ISTD-normalized quantified matrix |
| `results/sample_metadata.csv` | Per-sample metadata with QC flags |
| `results/metaboanalyst_input.csv` | MetaboAnalyst-compatible export (if enabled) |
| `diagnostic/feature_qc_report.csv` | Per-feature QC scores and tier verdicts |
| `diagnostic/sample_qc_report.csv` | Per-sample QC scores and tier verdicts |
| `results/qc_summary.xlsx` | Full QC workbook (5 sheets) |
| `plots/` | Seven composite dashboards (PNG and PDF) |
| `logs/pipeline.log` | Full run log |
| `config_used.yaml` | Exact configuration used for this run |

---

## Running from the command line

For large datasets or automated workflows, the CLI is recommended.
After completing setup:
```bash
# Windows
run_pipeline.bat

# macOS / Linux
bash run_pipeline.sh
```

Edit `config.yaml` to point to your data files before running.
Results are written to `output/[run_label]/`.

To skip input validation (not recommended for first runs):
```bash
python -m qc_pipeline.run_pipeline --config config.yaml --no-validate
```

---

## Further reading

- `README.md` — installation, input file formats, full parameter
  reference, troubleshooting
- `example_data/README_examples.md` — template file descriptions
- GitHub: https://github.com/JoseBozelli/omiqc
