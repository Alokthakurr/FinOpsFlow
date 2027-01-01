import json
from pathlib import Path

src = Path("data/processed/anomaly_alerts.json")
data = json.loads(src.read_text(encoding="utf-8")) if src.exists() else {"alerts": []}
alerts = data.get("alerts", [])
out = [{"severity": "HIGH", "event": "finopsflow.cost_spike", **a} for a in alerts]
dst = Path("data/processed/webhook_preview.json")
dst.write_text(json.dumps({"count": len(out), "payloads": out}, indent=2), encoding="utf-8")
print("Payloads:", len(out))
