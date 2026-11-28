from pathlib import Path

try:
    from stable_baselines3 import PPO
except ImportError as exc:
    raise SystemExit("Install RL dependencies with: pip install .[rl-train]") from exc

from scripts.load_aircraft import load_aircraft_dataset
from simulation.aircraft.waypoint import Waypoint
from simulation.core.state import AircraftState
from simulation.rl import AircraftWaypointEnv

root = Path(__file__).resolve().parents[1]
aircraft = load_aircraft_dataset(root / "datasets/aircraft/military.csv")["F-16"]
env = AircraftWaypointEnv(
    aircraft,
    AircraftState(altitude_m=1_000.0, velocity_ms=150.0, fuel_kg=500.0),
    [Waypoint("WP1", 5_000.0, 0.0), Waypoint("WP2", 10_000.0, 5_000.0)],
)
PPO("MlpPolicy", env, verbose=1, seed=7).learn(total_timesteps=10_000)
