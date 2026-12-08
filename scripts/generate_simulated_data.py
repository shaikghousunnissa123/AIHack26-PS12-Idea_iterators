"""Generate a realistic 30-day 15-minute Steel Industry Energy Consumption CSV for demo/testing."""

from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd


def generate_steel_energy_csv(output_path: Path, days: int = 30, seed: int = 42) -> Path:
    rng = np.random.default_rng(seed)
    start = datetime(2025, 1, 1, 0, 0)
    steps = days * 24 * 4  # 15-minute intervals

    rows = []
    for i in range(steps):
        ts = start + timedelta(minutes=15 * i)
        hour = ts.hour
        is_weekend = ts.weekday() >= 5

        if is_weekend:
            base = 18.0 + 6.0 * np.sin(2 * np.pi * hour / 24.0)
            load_type = "Light_Load"
        elif 8 <= hour < 22:
            base = 62.0 + 18.0 * np.sin(2 * np.pi * (hour - 6) / 16.0)
            load_type = "Maximum_Load" if 18 <= hour < 22 else "Medium_Load"
        else:
            base = 28.0 + 5.0 * np.cos(2 * np.pi * hour / 24.0)
            load_type = "Light_Load"

        usage = max(2.0, float(base + rng.normal(0, 3.5)))
        # Inject a few realistic spikes for anomaly detection testing
        if i in {250, 910, 1750, 2400}:
            usage *= 2.8

        co2 = round(usage * 0.0005, 5)
        nsm = hour * 3600 + ts.minute * 60
        rows.append(
            {
                "date": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "Usage_kWh": round(usage, 2),
                "Lagging_Current_Reactive.Power_kVarh": round(usage * 0.35, 2),
                "Leading_Current_Reactive_Power_kVarh": round(usage * 0.05, 2),
                "CO2(tCO2)": co2,
                "Lagging_Current_Power_Factor": round(float(rng.uniform(75.0, 98.0)), 2),
                "Leading_Current_Power_Factor": round(float(rng.uniform(90.0, 100.0)), 2),
                "NSM": nsm,
                "WeekStatus": "Weekend" if is_weekend else "Weekday",
                "Day_of_week": ts.strftime("%A"),
                "Load_Type": load_type,
            }
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_path, index=False)
    return output_path


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    out = project_root / "data" / "sample" / "steel_energy_sample.csv"
    generate_steel_energy_csv(out)
    print(f"Generated sample dataset at: {out}")
