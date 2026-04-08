# Retail Demand Pipeline

Python ETL project that ingests raw retail orders, validates records, builds clean fact rows, and emits an executive summary. The project is intentionally simple to run but demonstrates data engineering habits:

- schema validation
- rejected-row handling
- deterministic transformations
- run-rate and merchandising summaries
- unit tests
- warehouse-oriented SQL modeling

## Run

```bash
python -m src.pipeline --input data/orders.csv --output out/summary.json
```

## Test

```bash
python -m unittest discover -s tests
```

## Why It Plays Well For Recruiters

This repo shows clear ownership of ingestion, transformation, and analytics instead of only notebooks. The summary output now includes region-product revenue cuts, strongest-day detection, and a simple monthly run-rate forecast so it reads more like a lightweight analytics mart than a CSV script.
