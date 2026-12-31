from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
df = pd.read_csv("data/processed/unit_economics_scored.csv")
bu = df["business_unit"].iloc[0] if "business_unit" in df.columns else "Core-SaaS"
fig = go.Figure(go.Sankey(node={"label": ["Spend", bu, "Cost/1k"]}, link={"source": [0, 1], "target": [1, 2], "value": [round(df["total_daily_cost"].sum(), 2), round(df["cost_per_active_user"].mean() * 1000, 2)]}))
out = Path("data/processed/spend_sankey.html"); out.parent.mkdir(parents=True, exist_ok=True); fig.write_html(out); print("Saved:", out)
