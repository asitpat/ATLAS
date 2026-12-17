"""Evaluate a saved PPO policy on reproducible waypoint missions."""

import csv
import random
from pathlib import Path

from stable_baselines3 import PPO

from scripts.load_aircraft import load_aircraft_dataset
from simulation.aircraft.waypoint import Waypoint
from simulation.core.state import AircraftState
from simulation.rl import AircraftWaypointEnv


def make_env(aircraft, seed):
    rng = random.Random(seed)
    start_x, start_y = rng.uniform(-1_000, 1_000), rng.uniform(-1_000, 1_000)
    waypoints = [
        Waypoint("WP1", start_x + 5_000, start_y),
        Waypoint("WP2", start_x + 10_000, start_y + 5_000),
    ]
    return AircraftWaypointEnv(
        aircraft,
        AircraftState(altitude_m=rng.uniform(800, 1_200), velocity_ms=150, fuel_kg=500, x_m=start_x, y_m=start_y),
        waypoints,
        seed=seed,
    )


def main():
    root = Path(__file__).resolve().parents[1]
    aircraft = load_aircraft_dataset(root / "datasets/aircraft/military.csv")["F-22"]
    model = PPO.load(root / "outputs" / "aircraft_ppo")
    rows = []
    for episode in range(20):
        env = make_env(aircraft, episode)
        observation, _ = env.reset(seed=episode)
        total_reward = 0.0
        for _ in range(env.config.max_episode_steps):
            action, _ = model.predict(observation, deterministic=True)
            observation, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
            if terminated or truncated:
                break
        rows.append({"episode": episode, "reward": total_reward, "steps": info["steps"], "success": info["success"], "final_distance_m": info["distance_to_waypoint_m"]})
    output = root / "outputs" / "aircraft_ppo_evaluation.csv"
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    success_rate = sum(row["success"] for row in rows) / len(rows)
    print(f"wrote {output}; success_rate={success_rate:.1%}")


if __name__ == "__main__":
    main()
