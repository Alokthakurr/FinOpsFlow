from pathlib import Path
import pandas as pd


CANONICAL_COLUMNS = [
    "provider",
    "usage_date",
    "service_name",
    "instance_or_sku",
    "account_or_sub_id",
    "usage_quantity",
    "cost_amount",
    "currency",
]


def _pick_first_existing(df: pd.DataFrame, candidates: list[str], default_value=None) -> pd.Series:
    """Return a Series from the first matching column name or a constant default."""
    for col in candidates:
        if col in df.columns:
            return df[col]
    return pd.Series([default_value] * len(df), index=df.index)


def normalize_aws_df(df: pd.DataFrame) -> pd.DataFrame:
    """Map AWS CUR dataframe to the canonical billing schema."""
    usage_date_raw = _pick_first_existing(
        df,
        ["lineItem/UsageStartDate", "UsageStartDate", "usage_start_date", "usage_date"],
    )
    service_raw = _pick_first_existing(
        df,
        ["lineItem/ProductCode", "ProductCode", "service_name"],
        default_value="UnknownAWSService",
    )
    sku_raw = _pick_first_existing(
        df,
        ["product/instanceType", "InstanceType", "instance_or_sku"],
        default_value="unknown-instance",
    )
    account_raw = _pick_first_existing(
        df,
        ["lineItem/UsageAccountId", "UsageAccountId", "account_or_sub_id"],
        default_value="unknown-aws-account",
    )
    qty_raw = _pick_first_existing(
        df,
        ["lineItem/UsageAmount", "UsageAmount", "usage_quantity"],
        default_value=0.0,
    )
    cost_raw = _pick_first_existing(
        df,
        ["lineItem/UnblendedCost", "UnblendedCost", "cost_amount"],
        default_value=0.0,
    )
    currency_raw = _pick_first_existing(
        df,
        ["lineItem/CurrencyCode", "CurrencyCode", "currency"],
        default_value="USD",
    )

    out = pd.DataFrame(
        {
            "provider": "aws",
            "usage_date": pd.to_datetime(usage_date_raw, utc=True, errors="coerce"),
            "service_name": service_raw.astype("string").fillna("UnknownAWSService").str.strip(),
            "instance_or_sku": sku_raw.astype("string").fillna("unknown-instance").str.strip(),
            "account_or_sub_id": account_raw.astype("string").fillna("unknown-aws-account").str.strip(),
            "usage_quantity": pd.to_numeric(qty_raw, errors="coerce").fillna(0.0).astype("float64"),
            "cost_amount": pd.to_numeric(cost_raw, errors="coerce").fillna(0.0).astype("float64"),
            "currency": currency_raw.astype("string").fillna("USD").str.strip().str.upper(),
        }
    )
    return out[CANONICAL_COLUMNS]


def normalize_azure_df(df: pd.DataFrame) -> pd.DataFrame:
    """Map Azure billing dataframe to the canonical billing schema."""
    usage_date_raw = _pick_first_existing(
        df,
        ["UsageDateTime", "usageDateTime", "Date", "usage_date"],
    )
    service_raw = _pick_first_existing(
        df,
        ["ServiceName", "MeterCategory", "service_name"],
        default_value="UnknownAzureService",
    )
    sku_raw = _pick_first_existing(
        df,
        ["ArmSkuName", "SkuName", "instance_or_sku"],
        default_value="unknown-sku",
    )
    sub_raw = _pick_first_existing(
        df,
        ["SubscriptionId", "subscriptionId", "account_or_sub_id"],
        default_value="unknown-azure-sub",
    )
    qty_raw = _pick_first_existing(
        df,
        ["Quantity", "usage_quantity"],
        default_value=0.0,
    )
    cost_raw = _pick_first_existing(
        df,
        ["CostInBillingCurrency", "PreTaxCost", "cost_amount"],
        default_value=0.0,
    )
    currency_raw = _pick_first_existing(
        df,
        ["BillingCurrencyCode", "Currency", "currency"],
        default_value="USD",
    )

    out = pd.DataFrame(
        {
            "provider": "azure",
            "usage_date": pd.to_datetime(usage_date_raw, utc=True, errors="coerce"),
            "service_name": service_raw.astype("string").fillna("UnknownAzureService").str.strip(),
            "instance_or_sku": sku_raw.astype("string").fillna("unknown-sku").str.strip(),
            "account_or_sub_id": sub_raw.astype("string").fillna("unknown-azure-sub").str.strip(),
            "usage_quantity": pd.to_numeric(qty_raw, errors="coerce").fillna(0.0).astype("float64"),
            "cost_amount": pd.to_numeric(cost_raw, errors="coerce").fillna(0.0).astype("float64"),
            "currency": currency_raw.astype("string").fillna("USD").str.strip().str.upper(),
        }
    )
    return out[CANONICAL_COLUMNS]


def build_normalized_billing(
    aws_parquet: str | Path = "data/processed/aws_cur.parquet",
    azure_parquet: str | Path = "data/processed/azure_billing.parquet",
    output_parquet: str | Path = "data/processed/normalized_billing.parquet",
) -> pd.DataFrame:
    """Load AWS and Azure Parquet files, normalize to canonical schema, and write output."""
    aws_path = Path(aws_parquet)
    azure_path = Path(azure_parquet)
    out_path = Path(output_parquet)

    frames: list[pd.DataFrame] = []
    if aws_path.exists():
        frames.append(normalize_aws_df(pd.read_parquet(aws_path)))
    if azure_path.exists():
        frames.append(normalize_azure_df(pd.read_parquet(azure_path)))

    if not frames:
        raise FileNotFoundError(
            f"Neither {aws_path} nor {azure_path} was found. Run ingestion first."
        )

    combined = pd.concat(frames, ignore_index=True)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    combined.to_parquet(out_path, index=False)
    print(
        f"Wrote normalized Parquet: {out_path} ({len(combined):,} rows across {combined['provider'].nunique()} providers)"
    )
    return combined


if __name__ == "__main__":
    build_normalized_billing()