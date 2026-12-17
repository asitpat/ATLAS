from __future__ import annotations

import math

from simulation.aircraft.simulator import AircraftSimulation
from simulation.aircraft.waypoint_mission import WaypointMission
from simulation.core.state import AircraftState

from .config import AircraftEnvConfig
from .rewards import waypoint_reward
from .spaces import make_spaces
from .termination import aircraft_status

try:
    import gymnasium as gym
    import numpy as np

    _EnvBase = gym.Env
except ImportError:
    np = None
    _EnvBase = object


class AircraftWaypointEnv(_EnvBase):
    observation_names = (
        "altitude_fraction",
        "speed_fraction",
        "climb_rate_fraction",
        "heading_sin",
        "heading_cos",
        "waypoint_distance_fraction",
        "waypoint_bearing_sin",
        "waypoint_bearing_cos",
        "fuel_fraction",
        "remaining_waypoint_fraction",
    )

    def __init__(
        self,
        aircraft,
        initial_state: AircraftState,
        waypoints,
        config=None,
        *,
        seed=None,
    ):
        if not waypoints:
            raise ValueError("waypoints must contain at least one waypoint")
        self.aircraft, self._initial_state = aircraft, initial_state
        self._maximum_thrust_n = aircraft.thrust_n
        self._waypoint_data, self.config, self.seed_value = (
            tuple(waypoints),
            config or AircraftEnvConfig(),
            seed,
        )
        if self.config.max_episode_steps <= 0 or self.config.timestep_s <= 0:
            raise ValueError("episode steps and timestep must be positive")
        self.action_space, self.observation_space = make_spaces(
            len(self.observation_names)
        )
        self.reset(seed=seed)

    def reset(self, *, seed=None, options=None):
        del options
        if seed is not None:
            self.seed_value = seed
        self._state = AircraftState(**vars(self._initial_state))
        self.mission = WaypointMission(self._waypoint_data, self.config.reach_radius_m)
        self.simulation = AircraftSimulation(
            self.aircraft, self._state, timestep_s=self.config.timestep_s
        )
        self.steps, self.done = 0, False
        self.mission.update(self._state)
        observation = self._observation()
        if np is not None:
            observation = np.asarray(observation, dtype=np.float32)
        return observation, {"seed": self.seed_value}

    def step(self, action):
        if self.done:
            raise RuntimeError("episode is finished; call reset()")
        climb, heading, throttle = self._action(action)
        previous_distance = self._distance()
        self._state.climb_rate_ms, self._state.heading_deg = climb, heading
        # Throttle is applied for this step only; the source aircraft remains unchanged.
        self.aircraft.thrust_n = self._maximum_thrust_n * throttle
        self.simulation.step()
        self.mission.update(self._state)
        self.steps += 1
        distance = self._distance()
        observation = self._observation()
        terminated, truncated, reached, unsafe = aircraft_status(
            self._state, self.mission, self.steps, self.config.max_episode_steps
        )
        self.done = terminated or truncated
        reward = waypoint_reward(
            previous_distance,
            distance,
            reach_radius_m=self.config.reach_radius_m,
            fuel_burn_kg_s=self.aircraft.fuel_burn_kg_s,
            timestep_s=self.config.timestep_s,
            heading_error=abs(float(observation[6])),
            altitude_fraction=float(observation[0]),
            reached=reached,
            unsafe=unsafe,
        )
        return (
            (
                np.asarray(observation, dtype=np.float32)
                if np is not None
                else observation
            ),
            reward,
            terminated,
            truncated,
            {
                "distance_to_waypoint_m": distance,
                "steps": self.steps,
                "success": reached,
                "failure": unsafe,
                "time_s": self._state.time_s,
                "x_m": self._state.x_m,
                "y_m": self._state.y_m,
                "altitude_m": self._state.altitude_m,
            },
        )

    def _action(self, action):
        if len(action) not in (2, 3):
            raise ValueError("action must contain climb, heading, and optional throttle commands")
        if len(action) == 2:
            action = (*action, 1.0)
        values = [max(-1.0, min(1.0, float(value))) for value in action]
        return values[0] * self.config.max_climb_rate_ms, (
            self._state.heading_deg + values[1] * self.config.heading_step_deg
        ) % 360.0, (values[2] + 1.0) / 2.0

    def _distance(self):
        return float(self.mission.status(self._state)["distance_to_waypoint_m"])

    def _observation(self):
        status, target = self.mission.status(self._state), self.mission.current_waypoint
        distance = status["distance_to_waypoint_m"] if target else 0.0
        bearing = (
            math.degrees(
                math.atan2(target.x_m - self._state.x_m, target.y_m - self._state.y_m)
            )
            if target
            else 0.0
        )
        error = math.radians((bearing - self._state.heading_deg + 180) % 360 - 180)
        total = max(self.mission.waypoint_count, 1)
        return (
            self._state.altitude_m / self.config.max_altitude_m,
            self._state.velocity_ms / max(self.aircraft.max_speed_ms, 1.0),
            self._state.climb_rate_ms / self.config.max_climb_rate_ms,
            math.sin(math.radians(self._state.heading_deg)),
            math.cos(math.radians(self._state.heading_deg)),
            min(distance / self.config.max_altitude_m, 1.0),
            math.sin(error),
            math.cos(error),
            self._state.fuel_kg / max(self._initial_state.fuel_kg, 1.0),
            len(self.mission.remaining_waypoints) / total,
        )
