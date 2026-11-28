from pathlib import Path

from scripts.load_aircraft import load_aircraft_dataset
from simulation.aircraft.waypoint import Waypoint
from simulation.core.state import AircraftState
from simulation.rl import AircraftWaypointEnv, rollout
from simulation.rl.baseline import waypoint_policy
from simulation.rl.export import export_rollout

root = Path(__file__).resolve().parents[2]
aircraft = load_aircraft_dataset(root / "datasets/aircraft/military.csv")["F-22"]
state = AircraftState(altitude_m=1_000.0, velocity_ms=150.0, fuel_kg=500.0)
waypoints = [Waypoint("WP1", 5_000.0, 0.0), Waypoint("WP2", 10_000.0, 5_000.0)]
env = AircraftWaypointEnv(aircraft, state, waypoints)
records = rollout(env, waypoint_policy)
output = root / "outputs" / "f22_baseline.csv"
export_rollout(records, output)
print(f"wrote {len(records)} steps to {output}")
