# Grand Tunis Apartment Price Analysis

> A data-collection and cleaning project building a reliable foundation for
> apartment asking-price prediction in Greater Tunis.

This project brings together a web-scraping agent, a documented data-cleaning
workflow, exploratory analysis, and a separate neighborhood price-level
clustering study. The immediate deliverable is a traceable, analysis-ready
dataset. **The supervised price-prediction model is a planned next phase; no
trained model or predictive-performance results are included yet.**

## Project at a glance

- **Area:** Greater Tunis — Tunis, Ariana, Ben Arous, and Manouba.
- **Target concept:** advertised apartment sale price in Tunisian dinars (DT),
  not a confirmed transaction price.
- **Raw listings:** 1,562 records in JSON Lines format.
- **Cleaned listings:** 1,045 records retained after scope, duplicate, and
  quality checks.
- **Current analysis:** missingness, price and area distributions, location
  differences, outlier review, and relationships between price, surface, and
  bedrooms.
- **Prediction status:** planned; training, holdout evaluation, and model
  metrics remain to be implemented.

## Data collection

The collection agent is a separate Google Agent Development Kit (ADK)
application in [`agent_web_scraper/scraper_agent/`](agent_web_scraper/scraper_agent/).
It is kept separate from the core project package so its agent and MCP
dependencies can be managed independently.

The agent is configured to:

1. use **Scrapling** to fetch and extract listing-page content;
2. connect to the **Scrapling MCP server** over standard input/output;
3. load the bundled `scrapling-official` skill for Scrapling guidance; and
4. append extracted records to
   [`data/raw/grand_tunis_raw.jsonl`](data/raw/grand_tunis_raw.jsonl).

The prompts target listings on **Tecnocasa, Mubawab, and Tayara**. The raw
export also contains URLs from **Expat.com** and **Holprop**. These are not
equivalent claims: a site named in a scraping prompt is not necessarily
represented in the saved records. Some records have no URL, so source
attribution is incomplete. See
[`agent_web_scraper/scraper_agent/prompts.md`](agent_web_scraper/scraper_agent/prompts.md)
for the requested pages and extraction instructions.

The scraper asks the agent to retain raw listing text—such as the original
price, surface, property type, room description, location, and URL where
available. Cleaning is performed later so that source values remain available
for review. Do not commit credentials or local `.env` files.

## Data sources

### Scraped listing data

[`data/raw/grand_tunis_raw.jsonl`](data/raw/grand_tunis_raw.jsonl) is the
preserved input to the cleaning notebooks. Its records share a small set of
possible fields (`price`, `title`, `url`, `location`, `surface_rooms`,
`rooms`, `surface`, `type`), but not every record contains every field or uses
the same layout. This multi-site variation is one reason the audit and
standardization steps are explicit.

### Neighborhood price reference

The separate area dataset is stored under
[`data/processed/data_clustering/`](data/processed/data_clustering/). It covers
57 neighborhoods grouped into 23 sectors and is used in
[`notebooks/clustering/clustering.ipynb`](notebooks/clustering/clustering.ipynb)
to explore broad geographic price levels.

**Its source definition needs confirmation before interpretation or use in a
prediction model.** The project owner describes this dataset as prices per
square metre for land lots, while the existing
[`reports/clustering.md`](reports/clustering.md) describes apartment prices.
The CSVs do not currently establish a verifiable source URL or reference date.
Until this is resolved, treat its clusters as exploratory area-level context,
not as apartment-price ground truth or a validated model feature.

## Data preparation and current results

The cleaning workflow is organized as numbered notebooks in
[`notebooks/cleaning/`](notebooks/cleaning/):

| Notebook | Responsibility |
|---|---|
| `01_audit_raw.ipynb` | Inspect raw fields, layouts, missing values, and placeholder text without changing the source. |
| `02_standardize.ipynb` | Parse and normalize prices, surfaces, rooms, property types, and location fields while retaining raw values. |
| `03_scope_and_duplicates.ipynb` | Keep residential sale listings in Greater Tunis; record exclusions and identify duplicate or cross-site listings. |
| `04_outliers_and_missing.ipynb` | Review implausible values, recover details from titles, flag imputations, and calculate derived price-per-square-metre measures. |
| `05_validation_and_export.ipynb` | Validate the output, document columns, and export the cleaned data and supporting logs. |
| `06_visualization.ipynb` | Generate descriptive charts for missingness, prices, geography, composition, correlations, and outliers. |

The dated cleaned exports and supporting files are in
[`data/processed/data_cleaning/`](data/processed/data_cleaning/). The current
CSV contains 1,045 retained records from 1,562 raw records. The accompanying
exclusion log records 517 exclusions, including duplicates, non-residential
listings, rentals, listings outside the target area, ambiguous records, and
empty records.

Important cleaning decisions:

- Raw listing fields are retained alongside normalized fields for
  traceability.
- Sale prices are corrected when a recognizable unit convention is found;
  **missing sale prices are not imputed**, because price is the prediction
  target.
- Some missing surfaces and bedroom counts are estimated. Their values remain
  explicitly flagged (`surface_imputed`, `bedrooms_imputed`) so analyses can
  distinguish observed and estimated data.
- `price_m2` is calculated from a usable price and an observed surface.
  `price_m2_with_imputed` is a separate sensitivity measure that can use an
  estimated surface.
- Potential outliers are reviewed and flagged rather than removed
  automatically.

The current cleaned export has 390 imputed surfaces and 75 imputed bedroom
counts. These estimates improve field completeness but do not add observed
market evidence; their indicators should be retained in any later analysis.
About 185 retained records still have no usable price and cannot serve as
labelled examples for supervised price training.

Quality summaries are in
[`outputs/05_quality_scorecard.csv`](outputs/05_quality_scorecard.csv).
Exploratory cleaning figures are in [`outputs/`](outputs/), and the area
clustering figures are in
[`reports/figures_of_clustering/`](reports/figures_of_clustering/).
Figure counts and annotations should be regenerated or checked against the
current exports before publication.

## Area clustering

The clustering notebook keeps one row per sector (23 observations), standardizes
the minimum and maximum price-per-square-metre values, and applies K-Means.
It compares candidate cluster counts from 2 to 6 and uses four groups for the
current visualization: **Economic**, **Affordable**, **Intermediate /
dynamic**, and **High-end / coastal**. Hierarchical clustering using Ward's
method is included as a comparison.

These are descriptive categories derived from the supplied area-price
reference. They can help explore geographic differences or flag an unexpected
prediction for human review. They should not automatically reject a prediction:
even if the source is confirmed as land prices, land values are not a direct
measure of an apartment's price. Resolve the data-source definition and date
before using the clusters as prediction inputs or as a benchmark.

See [`reports/clustering.md`](reports/clustering.md) for the existing method
notes, figures, validation summary, and limitations.

## Repository structure

```text
.
├── agent_web_scraper/
│   └── scraper_agent/         # Separate ADK agent, prompts, and Scrapling skill
├── data/
│   ├── raw/                   # Preserved scraped source records
│   ├── interim/               # Intermediate cleaning outputs
│   └── processed/
│       ├── data_cleaning/     # Cleaned listings and audit files
│       └── data_clustering/   # Neighborhood/sector reference and clusters
├── notebooks/
│   ├── cleaning/              # Auditing, preparation, validation, charts
│   └── clustering/            # Area-level clustering analysis
├── outputs/                   # Cleaning scorecard and exploratory figures
├── reports/
│   └── figures_of_clustering/ # Clustering charts
├── src/house_price_tunis/     # Python package scaffold for reusable ML code
├── tests/                     # Automated tests
├── report.md                  # Detailed brief for writing the project report
├── requirements.txt           # Root analysis/project dependencies
└── pyproject.toml             # Python package and build configuration
```

## Getting started

Use a standard, non-free-threaded Python 3.10 or newer. From the repository
root, create and activate the project's virtual environment, then install the
root dependencies and development tools. The example uses standard Python
3.13; if you use another supported standard Python version, replace `3.13` with
that version:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e ".[dev]"
```

The ADK scraper is a separate application and should use its own virtual
environment and dependencies. Configure the required model credentials
locally before running it; never put secrets in source control. The agent
instructions and page prompts are in `agent_web_scraper/scraper_agent/`.

## Reproducing the analyses

1. Keep the source JSONL in `data/raw/` unchanged.
2. Run the cleaning notebooks in order from `01_audit_raw.ipynb` through
   `06_visualization.ipynb` in `notebooks/cleaning/`.
3. Run `notebooks/clustering/clustering.ipynb` separately for the area
   reference analysis.
4. Compare regenerated figures and exports with the checked-in outputs; record
   any changed counts or decisions.

Run the automated tests from the project root:

```powershell
python -m pytest
```

Dataset files, virtual environments, credentials, and generated artifacts may
be excluded from Git by `.gitignore`; check the ignore rules before expecting
large or local-only data files to appear in a clone.

## Planned next phase: apartment-price prediction

The next phase is supervised regression:

1. Use only listings with an observed or unit-corrected `price_clean` target.
2. Select predictors available at prediction time, such as surface, bedrooms,
   property type, and location.
3. Split the labelled data into training and held-out evaluation sets before
   fitting imputers, encoders, or other preprocessing, to avoid data leakage.
4. Compare a simple baseline with suitable regression models.
5. Evaluate against held-out observed prices using interpretable error
   measures such as MAE and RMSE, and inspect errors across locations and
   property types.
6. Consider the area categories as a separate review signal only after their
   source and timing are verified.

No model has been trained or evaluated in the current project state. The
directories under `src/house_price_tunis/` are scaffolding for the future
reusable pipeline, not evidence of completed model functionality.

## Project documentation

- [`report.md`](report.md) — detailed source-grounded brief for preparing the
  final project report, including figure annotations and open verification
  points.
- [`reports/clustering.md`](reports/clustering.md) — clustering methodology
  and existing interpretation; its description of the reference dataset
  should be reconciled with the source clarification above.
