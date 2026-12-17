import csv
from pathlib import Path


def export_rollout(records, filepath):
    """Write rollout metrics to a simple, spreadsheet-friendly CSV."""
    rows = []
    for index, record in enumerate(records):
        rows.append(
            {
                "step": index + 1,
                "reward": record["reward"],
                "action_climb": record["action"][0],
                "action_heading": record["action"][1],
                "action_throttle": record["action"][2],
                "distance_to_waypoint_m": record.get("distance_to_waypoint_m", 0.0),
                "success": record.get("success", False),
                "failure": record.get("failure", False),
            "time_s": record.get("time_s", 0.0),
            "x_m": record.get("x_m", 0.0),
            "y_m": record.get("y_m", 0.0),
            "altitude_m": record.get("altitude_m", 0.0),
            }
        )
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys() if rows else ["step"])
        writer.writeheader()
        writer.writerows(rows)
