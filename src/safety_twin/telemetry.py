"""Generate explicitly synthetic industrial telemetry for software testing."""
from __future__ import annotations
import random
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

def generate_telemetry(rows=300, seed=7):
    rng = random.Random(seed)
    records = []
    for i in range(rows):
        # Illustrative ranges only; NOT engineering limits or alarm setpoints.
        records.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "sample_id": i,
            "pressure_kpa": round(rng.uniform(250, 420), 2),
            "temperature_c": round(rng.uniform(25, 85), 2),
            "gas_ppm": round(rng.uniform(0, 35), 2),
            "vibration_mm_s": round(rng.uniform(0.2, 8.0), 2),
            "equipment_state": rng.choice(["ACTIVE", "INACTIVE"]),
            "data_origin": "SYNTHETIC_DEMO_NOT_REAL_SENSOR_DATA"
        })
    return pd.DataFrame(records)

def save_telemetry(path="data/sample/telemetry.csv", rows=300, seed=7):
    out = Path(path); out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_telemetry(rows, seed); df.to_csv(out, index=False); return df
