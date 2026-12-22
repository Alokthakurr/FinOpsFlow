# FinOpsFlow

Multi-cloud billing normalization and cost aggregation pipeline for AWS and Azure usage reports.

## Project Structure
- ingestion/schema.py — Canonical schema definitions and dtype mappings.
- ingestion/normalize_billing.py — Normalizes raw cloud billing data into the canonical Parquet schema.
- ingestion/aggregate-billing.py — Generates cost summaries (by_provider, by_service, by_account, by_day).
- ingestion/__init__.py — Package exports and safe loader for aggregate-billing.py.
- tests/test_pipeline.py — Unit and smoke tests for the aggregation pipeline.

## Setup & Usage
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt