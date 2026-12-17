import math


def waypoint_policy(observation):
    """Simple proportional policy for smoke tests and baseline comparisons."""
    heading_sin = observation[6]
    heading_cos = observation[7]
    heading_error = math.atan2(heading_sin, heading_cos)
    heading_action = max(-1.0, min(1.0, heading_error / math.radians(30.0)))
    altitude = observation[0]
    climb_action = 0.5 if altitude < 0.25 else (-0.25 if altitude > 0.75 else 0.0)
    return (climb_action, heading_action, 1.0)
