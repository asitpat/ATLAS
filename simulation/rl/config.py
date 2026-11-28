from dataclasses import dataclass


@dataclass(frozen=True)
class AircraftEnvConfig:
    timestep_s: float = 1.0
    reach_radius_m: float = 1_000.0
    max_episode_steps: int = 2_000
    max_altitude_m: float = 20_000.0
    max_climb_rate_ms: float = 30.0
    heading_step_deg: float = 30.0
