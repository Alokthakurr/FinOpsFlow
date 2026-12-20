import importlib.util
from pathlib import Path
import pandas as pd
import pytest

EXPECTED_COLUMNS = [
    "provider",
    "usage_date",
    "service_name",
    "instance_or_sku",
    "account_or_sub_id",
    "usage_quantity",
    "cost_amount",
    "currency",
]

_spec = importlib.util.spec_from_file_location(
    "aggregate_billing",
    Path("ingestion/aggregate-billing.py"),
)
_agg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_agg)
summarize_billing = _agg.summarize_billing
run_cost_aggregation = _agg.run_cost_aggregation