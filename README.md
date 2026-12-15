# Tunis House Price Prediction

## Data collection

The project has a separate Google Agent Development Kit (ADK) application in
`agent_web_scraper/`. It uses [Scrapling](https://scrapling.readthedocs.io/) to
fetch and extract real-estate listing data from pages such as Tecnocasa,
Mubawab, and Tayara.

The agent includes the `scrapling-official` skill, which provides Scrapling
usage guidance to the agent. Its `root_agent` is configured with the
`gemini-3.1-flash-lite` model and connects to the Scrapling MCP server over
standard input/output (stdio). The agent also has a `save_raw_listings` tool:
it appends scraped records as JSON Lines to
`data/raw/grand_tunis_raw.jsonl`. Scraped values are kept raw for the later
cleaning stage.

## Problem statement

This project aims to predict apartment asking prices in Grand Tunis from
real-estate listing data. The collected records provide inputs such as
location, property type, price, surface, and room details. The machine-learning
workflow will prepare and clean the data, build model features, train
regression models, and evaluate their performance.

## Project structure

```text
.
├── agent_web_scraper/
│   └── scraper_agent/       # Google ADK agent and Scrapling integration
├── data/
│   ├── raw/                 # Original, unchanged source data
│   ├── interim/             # Intermediate cleaning outputs
│   └── processed/           # Model-ready datasets
├── notebooks/               # Exploratory analysis and experiments
├── artifacts/
│   └── models/              # Saved, trained models
├── reports/
│   └── figures/             # Generated charts
├── src/house_price_tunis/
│   ├── data/                # Loading and cleaning
│   ├── features/            # Feature preparation
│   ├── models/              # Training and prediction
│   └── evaluation/          # Metrics and evaluation outputs
└── tests/                   # Automated tests
```

## Setup

Use Python 3.10 or newer. From the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
```

## Suggested workflow

1. Put the source dataset in `data/raw/` and keep it unchanged.
2. Explore columns, types, missing values, duplicates, and target values in
   `notebooks/`.
3. Implement repeatable loading and cleaning in `src/house_price_tunis/data/`.
   Save intermediate and cleaned data under `data/interim/` and
   `data/processed/`.
4. Build preprocessing and feature transformations in
   `src/house_price_tunis/features/`. Fit transformations on training data only
   to avoid data leakage.
5. Train and persist models from `src/house_price_tunis/models/` under
   `artifacts/models/`.
6. Evaluate against a held-out test set; keep evaluation code in
   `src/house_price_tunis/evaluation/` and generated charts in
   `reports/figures/`.
7. Add tests for cleaning, feature preparation, and model behavior in `tests/`.

Run the test suite with:

```powershell
python -m pytest
```

Dataset files and generated model artifacts are excluded from version control by
default; the directory placeholders are retained.
