from pathlib import Path
import pandas as pd


def summarize_billing(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Build provider, service, account/subscription, and daily cost summaries."""
    working = df.copy()
    working["cost_amount"] = pd.to_numeric(working["cost_amount"], errors="coerce").fillna(0.0)
    working["usage_quantity"] = pd.to_numeric(working["usage_quantity"], errors="coerce").fillna(0.0)
    working["usage_date"] = pd.to_datetime(working["usage_date"], utc=True, errors="coerce")
    working["usage_day"] = working["usage_date"].dt.floor("D")

    by_provider = (
        working.groupby(["provider", "currency"], dropna=False, as_index=False)
        .agg(
            total_cost=("cost_amount", "sum"),
            total_quantity=("usage_quantity", "sum"),
            row_count=("cost_amount", "size"),
        )
        .sort_values("total_cost", ascending=False)
    )

    by_service = (
        working.groupby(["provider", "service_name", "currency"], dropna=False, as_index=False)
        .agg(
            total_cost=("cost_amount", "sum"),
            total_quantity=("usage_quantity", "sum"),
            row_count=("cost_amount", "size"),
        )
        .sort_values("total_cost", ascending=False)
    )

    by_account = (
        working.groupby(["provider", "account_or_sub_id", "currency"], dropna=False, as_index=False)
        .agg(
            total_cost=("cost_amount", "sum"),
            total_quantity=("usage_quantity", "sum"),
            row_count=("cost_amount", "size"),
        )
        .sort_values("total_cost", ascending=False)
    )

    by_day = (
        working.groupby(["provider", "usage_day", "currency"], dropna=False, as_index=False)
        .agg(
            total_cost=("cost_amount", "sum"),
            total_quantity=("usage_quantity", "sum"),
            row_count=("cost_amount", "size"),
        )
        .sort_values(["provider", "usage_day"])
    )

    return {
        "by_provider": by_provider,
        "by_service": by_service,
        "by_account": by_account,
        "by_day": by_day,
    }


def run_cost_aggregation(
    input_parquet: str | Path = "data/processed/normalized_billing.parquet",
    output_dir: str | Path = "data/processed/summaries",
) -> dict[str, pd.DataFrame]:
    """Load normalized billing Parquet and write summary Parquet tables."""
    src = Path(input_parquet)
    if not src.exists():
        raise FileNotFoundError(
            f"Normalized billing file not found: {src}. Run normalize_billing first."
        )

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(src)
    summaries = summarize_billing(df)

    for name, summary_df in summaries.items():
        target = out_dir / f"{name}.parquet"
        summary_df.to_parquet(target, index=False)
        print(f"Wrote {name}: {target} ({len(summary_df):,} rows)")

    return summaries


if _name_ == "_main_":
    run_cost_aggregation()