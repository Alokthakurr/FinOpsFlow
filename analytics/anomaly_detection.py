import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

INPUT_PATH = Path("data/processed/unit_economics.csv")
OUT_ALERTS = Path("data/processed/anomaly_alerts.json")
OUT_SCORED = Path("data/processed/unit_economics_scored.csv")


def detect_anomalies(contamination: float = 0.1) -> dict:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Missing {INPUT_PATH}. Run: python analytics/unit_economics.py")

    df = pd.read_csv(INPUT_PATH)
    if len(df) < 5:
        raise ValueError("Need at least 5 rows to run Isolation Forest anomaly detection.")

    metric_col = "cost_per_active_user" if "cost_per_active_user" in df.columns else "total_daily_cost"
    features = df[[metric_col, "total_daily_cost"]].fillna(0.0)

    model = IsolationForest(contamination=contamination, random_state=42)
    preds = model.fit_predict(features)
    scores = model.decision_function(features)

    df["anomaly_flag"] = np.where(preds == -1, 1, 0)
    df["anomaly_score"] = scores.round(4)

    median_val = float(df[metric_col].median())
    anomalies = []
    for _, row in df[df["anomaly_flag"] == 1].iterrows():
        val = float(row[metric_col])
        pct_above = round(((val - median_val) / median_val) * 100, 2) if median_val else 0.0
        anomalies.append({
            "usage_date": str(row.get("usage_date", "")),
            "metric": metric_col,
            "value": round(val, 4),
            "median_baseline": round(median_val, 4),
            "pct_vs_median": pct_above,
            "anomaly_score": float(row["anomaly_score"]),
            "webhook_event": "finopsflow.cost_spike.detected",
        })

    OUT_SCORED.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_SCORED, index=False)

    payload = {
        "project": "FinOpsFlow",
        "total_rows_scanned": int(len(df)),
        "anomalies_found": int(len(anomalies)),
        "alerts": anomalies,
    }
    OUT_ALERTS.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"Scanned {len(df)} rows | Anomalies found: {len(anomalies)}")
    print(f"Saved scored data: {OUT_SCORED}")
    print(f"Saved alert payload: {OUT_ALERTS}")
    return payload


if __name__ =="_main__":
    detect_anomalies()
