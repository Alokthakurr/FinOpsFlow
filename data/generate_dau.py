from pathlib import Path
import numpy as np
import pandas as pd

OUTPUT_PATH = Path("data/raw/daily_active_users.csv")


def generate_dau(start_date: str = "2026-11-01", days: int = 30) -> None:
    rng = np.random.default_rng(42)
    dates = pd.date_range(start=start_date, periods=days, freq="D")
    rows = []
    for d in dates:
        active_users = int(rng.integers(1200, 2500))
        premium_users = int(active_users * rng.uniform(0.18, 0.30))
        rows.append({
            "usage_date": d.strftime("%Y-%m-%d"),
            "daily_active_users": active_users,
            "premium_users": premium_users,
            "business_unit": "Core-SaaS",
        })
    df = pd.DataFrame(rows)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Generated {len(df)} rows at {OUTPUT_PATH}")


if __name__ == "__main__":
    generate_dau()
