import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.safety_twin.telemetry import save_telemetry

if __name__ == "__main__":
    df = save_telemetry()
    print(f"Saved {len(df)} synthetic rows to data/sample/telemetry.csv")