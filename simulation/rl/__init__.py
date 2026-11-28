"""Small reinforcement-learning adapters for ATLAS simulations.

The adapters intentionally keep Gymnasium optional.  They expose the familiar
``reset``/``step`` protocol and can be used directly or wrapped by Gymnasium.
"""

from .aircraft_env import AircraftWaypointEnv
from .config import AircraftEnvConfig
from .evaluation import rollout

__all__ = ["AircraftWaypointEnv", "AircraftEnvConfig", "rollout"]
