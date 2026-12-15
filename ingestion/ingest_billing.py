from ingestion.schema import (
    AWS_CUR_REQUIRED_COLUMNS,
    AZURE_BILLING_REQUIRED_COLUMNS,
    AWS_DTYPE_MAP,
    AZURE_DTYPE_MAP,
)

from pathlib import Path
import pandas as pd


def ingest_csv_to_parquet(
    input_csv: str | Path,
    output_parquet: str | Path,
    required_columns: list[str],
    dtype_map: dict[str, str],
    date_column: str,
) -> Path:
    """Validate required columns, parse dates, deduplicate rows, and write Parquet."""
    src = Path(input_csv)
    dst = Path(output_parquet)
    dst.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(src)
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in {src}: {missing}")

    df = df[required_columns].drop_duplicates().copy()
    df[date_column] = pd.to_datetime(df[date_column], utc=True, errors="coerce")

    for col, dtype in dtype_map.items():
        if col in df.columns and col != date_column:
            if dtype in ("float64", "int64", "string"):
                df[col] = df[col].astype(dtype, errors="ignore")

    df.to_parquet(dst, index=False)
    print(f"Wrote Parquet: {dst} ({len(df):,} rows)")
    return dst


if __name__ == "__main__":
    ingest_csv_to_parquet(
        "data/raw/aws_cur_sample.csv",
        "data/processed/aws_cur.parquet",
        AWS_CUR_REQUIRED_COLUMNS,
        AWS_DTYPE_MAP,
        "lineItem/UsageStartDate",
    )
    ingest_csv_to_parquet(
        "data/raw/azure_billing_sample.csv",
        "data/processed/azure_billing.parquet",
        AZURE_BILLING_REQUIRED_COLUMNS,
        AZURE_DTYPE_MAP,
        "UsageDateTime",
    )