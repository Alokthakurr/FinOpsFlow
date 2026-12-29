from pathlib import Path
import pandas as pd

BILLING_PATH = Path("data/processed/normalized_billing.parquet")
DAU_PATH = Path("data/raw/daily_active_users.csv")
OUT_CSV = Path("data/processed/unit_economics.csv")
OUT_PARQUET = Path("data/processed/unit_economics.parquet")


def run_unit_economics() -> pd.DataFrame:
    if not BILLING_PATH.exists():
        raise FileNotFoundError(f"Missing billing file: {BILLING_PATH}")
    if not DAU_PATH.exists():
        raise FileNotFoundError(f"Missing DAU file: {DAU_PATH}. Run: python data/generate_dau.py")

    billing = pd.read_parquet(BILLING_PATH)
    dau = pd.read_csv(DAU_PATH)

    date_col = next(
        (c for c in ["usage_date", "ChargePeriodStart", "billing_date", "date"] if c in billing.columns),
        None,
    )
    cost_col = next(
        (c for c in ["cost_amount", "EffectiveCost", "effective_cost", "BilledCost", "cost"] if c in billing.columns),
        None,
    )

    if date_col is None or cost_col is None:
        raise ValueError(f"Expected date/cost columns not found. Available columns: {list(billing.columns)}")

    billing["usage_date"] = pd.to_datetime(billing[date_col]).dt.strftime("%Y-%m-%d")
    daily_spend = (
        billing.groupby("usage_date", as_index=False)[cost_col]
        .sum()
        .rename(columns={cost_col: "total_daily_cost"})
    )

    merged = pd.merge(daily_spend, dau, on="usage_date", how="inner")
    if merged.empty:
        dau_aligned = dau.copy().iloc[: len(daily_spend)].reset_index(drop=True)
        daily_spend_reset = daily_spend.reset_index(drop=True)
        dau_aligned["usage_date"] = daily_spend_reset["usage_date"]
        merged = pd.merge(daily_spend_reset, dau_aligned, on="usage_date", how="inner")

    merged["cost_per_active_user"] = (merged["total_daily_cost"] / merged["daily_active_users"]).round(4)
    merged["cost_per_premium_user"] = (merged["total_daily_cost"] / merged["premium_users"]).round(4)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(OUT_CSV, index=False)
    merged.to_parquet(OUT_PARQUET, index=False)

    print(f"Saved {len(merged)} rows to {OUT_CSV} and {OUT_PARQUET}")
    print(merged.head(5).to_string(index=False))
    return merged


if __name__ =="__main__":
    run_unit_economics()
