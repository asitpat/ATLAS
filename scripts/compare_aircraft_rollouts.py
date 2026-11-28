import csv
from pathlib import Path


def summarize(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    return {
        "steps": len(rows),
        "reward": sum(float(row["reward"]) for row in rows),
        "final_distance_m": float(rows[-1]["distance_to_waypoint_m"]) if rows else 0.0,
        "success": any(row["success"] == "True" for row in rows),
        "max_altitude_m": max((float(row["altitude_m"]) for row in rows), default=0.0),
    }


root = Path(__file__).resolve().parents[1]
baseline = summarize(root / "outputs" / "f22_baseline.csv")
optimized = summarize(root / "outputs" / "f22_optimized.csv")
print("metric,baseline,optimized,change")
for key in baseline:
    before, after = baseline[key], optimized[key]
    if isinstance(before, bool):
        change = after != before
    else:
        change = round(after - before, 3)
    print(f"{key},{before},{after},{change}")
