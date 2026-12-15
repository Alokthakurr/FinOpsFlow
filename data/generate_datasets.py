from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
import pandas as pd


def generate_aws_cur_csv(output_path: str | Path, rows: int = 20000, seed: int = 42) -> Path:
    """Generate a synthetic AWS Cost and Usage Report CSV matching FinOpsFlow schema."""
    rng = np.random.default_rng(seed)
    start_dt = datetime(2026, 11, 1, tzinfo=timezone.utc)

    products = ["AmazonEC2", "AmazonS3", "AmazonRDS", "AWSLambda", "AmazonEKS"]
    instance_types = ["t3.medium", "m6i.large", "r6i.xlarge", "c6i.large", "db.t3.medium", "N/A"]
    accounts = ["111122223333", "444455556666", "777788889999", "101020203030"]

    hours_offset = rng.integers(0, 24 * 30, size=rows)
    timestamps = [(start_dt + timedelta(hours=int(h))).isoformat() for h in hours_offset]
    chosen_products = rng.choice(products, size=rows, p=[0.35, 0.20, 0.20, 0.10, 0.15])
    chosen_instances = np.where(
        np.isin(chosen_products, ["AmazonEC2", "AmazonRDS"]),
        rng.choice(instance_types[:-1], size=rows),
        "N/A",
    )
    chosen_accounts = rng.choice(accounts, size=rows)
    usage_amount = np.round(rng.uniform(0.1, 100.0, size=rows), 4)
    unit_rate = np.round(rng.uniform(0.02, 1.50, size=rows), 4)
    unblended_cost = np.round(usage_amount * unit_rate, 4)

    # Inject realistic high-cost spikes
    spike_idx = rng.choice(rows, size=max(10, rows // 200), replace=False)
    unblended_cost[spike_idx] = np.round(unblended_cost[spike_idx] * 8.5, 4)

    df = pd.DataFrame(
        {
            "lineItem/UsageStartDate": timestamps,
            "lineItem/ProductCode": chosen_products,
            "product/instanceType": chosen_instances,
            "lineItem/UsageAccountId": chosen_accounts,
            "lineItem/UsageAmount": usage_amount,
            "lineItem/UnblendedCost": unblended_cost,
        }
    )

    # Add minor duplicate rows and missing metadata to test cleaning logic
    dupes = df.iloc[:15].copy()
    df = pd.concat([df, dupes], ignore_index=True)
    df.loc[0, "product/instanceType"] = None

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Created AWS CUR dataset: {out} ({len(df):,} rows)")
    return out


def generate_azure_billing_csv(output_path: str | Path, rows: int = 20000, seed: int = 84) -> Path:
    """Generate a synthetic Azure Billing CSV matching FinOpsFlow schema."""
    rng = np.random.default_rng(seed)
    start_dt = datetime(2026, 11, 1, tzinfo=timezone.utc)

    services = ["Virtual Machines", "Storage", "Azure SQL Database", "AKS", "Functions"]
    skus = ["Standard_D2s_v5", "Standard_B2s", "Standard_E4s_v5", "LRS_Hot", "GP_Gen5_2"]
    subscriptions = ["sub-prod-01", "sub-dev-02", "sub-analytics-03", "sub-shared-04"]

    hours_offset = rng.integers(0, 24 * 30, size=rows)
    timestamps = [(start_dt + timedelta(hours=int(h))).isoformat() for h in hours_offset]
    chosen_services = rng.choice(services, size=rows, p=[0.35, 0.20, 0.20, 0.15, 0.10])
    chosen_skus = rng.choice(skus, size=rows)
    chosen_subs = rng.choice(subscriptions, size=rows)
    quantity = np.round(rng.uniform(0.5, 120.0, size=rows), 4)
    rate = np.round(rng.uniform(0.015, 1.25, size=rows), 4)
    cost = np.round(quantity * rate, 4)

    spike_idx = rng.choice(rows, size=max(10, rows // 200), replace=False)
    cost[spike_idx] = np.round(cost[spike_idx] * 7.0, 4)

    df = pd.DataFrame(
        {
            "UsageDateTime": timestamps,
            "ServiceName": chosen_services,
            "ArmSkuName": chosen_skus,
            "SubscriptionId": chosen_subs,
            "Quantity": quantity,
            "CostInBillingCurrency": cost,
        }
    )

    dupes = df.iloc[:15].copy()
    df = pd.concat([df, dupes], ignore_index=True)
    df.loc[1, "ArmSkuName"] = None

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Created Azure Billing dataset: {out} ({len(df):,} rows)")
    return out


if __name__ == "__main__":
    generate_aws_cur_csv("data/raw/aws_cur_sample.csv", rows=20000)
    generate_azure_billing_csv("data/raw/azure_billing_sample.csv", rows=20000)