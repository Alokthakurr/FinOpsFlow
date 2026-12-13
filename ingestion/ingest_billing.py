from pathlib import Path
import pandas as pd
from schema import (
    AWS_CUR_REQUIRED_COLUMNS,
    AZURE_BILLING_REQUIRED_COLUMNS,
    AWS_DTYPE_MAP,
    AZURE_DTYPE_MAP,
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


def clean_billing_dataframe(
    df: pd.DataFrame,
    date_col: str,
    cost_col: str,
    qty_col: str,
    dtype_map: dict[str, str],
    source_name: str,
) -> pd.DataFrame:
    """Clean, cast dtypes, deduplicate, and filter invalid billing records."""
    initial_rows = len(df)
    cleaned = df.copy()

    # Remove exact duplicate rows
    cleaned = cleaned.drop_duplicates()

    # Parse timestamps and drop records with unparseable dates
    cleaned[date_col] = pd.to_datetime(cleaned[date_col], errors="coerce", utc=True)
    cleaned = cleaned.dropna(subset=[date_col])

    # Coerce numeric usage and cost columns and drop missing or negative costs
    cleaned[qty_col] = pd.to_numeric(cleaned[qty_col], errors="coerce").fillna(0.0)
    cleaned[cost_col] = pd.to_numeric(cleaned[cost_col], errors="coerce")
    cleaned = cleaned.dropna(subset=[cost_col])
    cleaned = cleaned[cleaned[cost_col] >= 0.0]

    # Fill missing string metadata fields with 'Unknown' and enforce dtypes
    for col, target_dtype in dtype_map.items():
        if target_dtype == "string":
            cleaned[col] = cleaned[col].fillna("Unknown").astype("string").str.strip()
        else:
            cleaned[col] = cleaned[col].astype(target_dtype)

    cleaned = cleaned.reset_index(drop=True)
    print(f"[{source_name}] Cleaned rows: {initial_rows:,} -> {len(cleaned):,}")
    return cleaned


def save_to_parquet(df: pd.DataFrame, output_path: str | Path) -> Path:
    """Export a cleaned DataFrame to compressed Parquet format using PyArrow."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, engine="pyarrow", compression="snappy", index=False)
    size_kb = out.stat().st_size / 1024
    print(f"[Parquet] Saved {len(df):,} rows to {out} ({size_kb:.2f} KB)")
    return out


def ingest_aws_cur(raw_csv: str | Path, output_parquet: str | Path) -> Path:
    """End-to-end ingestion for AWS Cost & Usage Report CSV."""
    df = load_raw_csv(raw_csv)
    validate_columns(df, AWS_CUR_REQUIRED_COLUMNS, "AWS_CUR")
    cleaned = clean_billing_dataframe(
        df=df,
        date_col="lineItem/UsageStartDate",
        cost_col="lineItem/UnblendedCost",
        qty_col="lineItem/UsageAmount",
        dtype_map=AWS_DTYPE_MAP,
        source_name="AWS_CUR",
    )
    return save_to_parquet(cleaned, output_parquet)


def ingest_azure_billing(raw_csv: str | Path, output_parquet: str | Path) -> Path:
    """End-to-end ingestion for Azure Billing CSV."""
    df = load_raw_csv(raw_csv)
    validate_columns(df, AZURE_BILLING_REQUIRED_COLUMNS, "AZURE_BILLING")
    cleaned = clean_billing_dataframe(
        df=df,
        date_col="UsageDateTime",
        cost_col="CostInBillingCurrency",
        qty_col="Quantity",
        dtype_map=AZURE_DTYPE_MAP,
        source_name="AZURE_BILLING",
    )
    return save_to_parquet(cleaned, output_parquet)


if __name__ == "_main_":
    print("FinOpsFlow Day 4 Ingestion & Cleaning pipeline ready.")
    print(f"AWS schema columns: {len(AWS_CUR_REQUIRED_COLUMNS)} | Azure schema columns: {len(AZURE_BILLING_REQUIRED_COLUMNS)}")