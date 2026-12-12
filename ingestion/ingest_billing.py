from pathlib import Path
import pandas as pd
from schema import (
    AWS_CUR_REQUIRED_COLUMNS,
    AZURE_BILLING_REQUIRED_COLUMNS,
)


def validate_columns(df: pd.DataFrame, required_columns: list[str], source_name: str) -> None:
    """Ensure all expected columns exist in the raw billing DataFrame."""
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"[{source_name}] Missing required columns: {missing}")


def load_raw_csv(file_path: str | Path) -> pd.DataFrame:
    """Load a raw billing CSV file into a Pandas DataFrame."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Raw billing file not found: {path}")
    return pd.read_csv(path, low_memory=False)


def save_to_parquet(df: pd.DataFrame, output_path: str | Path) -> Path:
    """Export a cleaned DataFrame to compressed Parquet format using PyArrow."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, engine="pyarrow", compression="snappy", index=False)
    return out


if _name_ == "_main_":
    print("FinOpsFlow Billing Ingestion module initialized.")
    print(f"Expected AWS columns ({len(AWS_CUR_REQUIRED_COLUMNS)}): {AWS_CUR_REQUIRED_COLUMNS}")
    print(f"Expected Azure columns ({len(AZURE_BILLING_REQUIRED_COLUMNS)}): {AZURE_BILLING_REQUIRED_COLUMNS}")