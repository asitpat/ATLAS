from pathlib import Path

try:
    from stable_baselines3 import PPO
except ImportError as exc:
    raise SystemExit("Install RL dependencies with: pip install .[rl-train]") from exc

from scripts.load_aircraft import load_aircraft_dataset
from simulation.aircraft.waypoint import Waypoint
from simulation.core.state import AircraftState
from simulation.rl import AircraftWaypointEnv
from simulation.rl.export import export_rollout

root = Path(__file__).resolve().parents[1]
aircraft = load_aircraft_dataset(root / "datasets/aircraft/military.csv")["F-22"]
env = AircraftWaypointEnv(
    aircraft,
    AircraftState(altitude_m=1_000.0, velocity_ms=150.0, fuel_kg=500.0),
    [Waypoint("WP1", 5_000.0, 0.0), Waypoint("WP2", 10_000.0, 5_000.0)],
)
model = PPO(
    "MlpPolicy", env, n_steps=512, batch_size=64, learning_rate=3e-4, verbose=1, seed=7
)
model.learn(total_timesteps=100_000)
checkpoint = root / "outputs" / "aircraft_ppo"
model.save(checkpoint)
observation, _ = env.reset(seed=8)
records = []


for _ in range(env.config.max_episode_steps):
    action, _ = model.predict(observation, deterministic=True)
    observation, reward, terminated, truncated, info = env.step(action)
    records.append({"action": action, "reward": reward, **info})
    if terminated or truncated:
        break
export_rollout(records, root / "outputs" / "f22_ppo_rollout.csv")
print(
    f"saved {checkpoint}.zip; evaluation reward={sum(r['reward'] for r in records):.2f}, steps={len(records)}"
)
