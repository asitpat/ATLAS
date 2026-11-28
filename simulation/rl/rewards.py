def waypoint_reward(
    previous_distance,
    distance,
    *,
    reach_radius_m,
    fuel_burn_kg_s,
    timestep_s,
    heading_error=0.0,
    altitude_fraction=0.5,
    reached=False,
    unsafe=False,
):
    reward = (previous_distance - distance) / max(reach_radius_m, 1.0) - 0.01
    reward -= 0.001 * fuel_burn_kg_s * timestep_s
    reward -= 0.02 * abs(heading_error)
    reward -= 0.01 * max(0.0, abs(altitude_fraction - 0.5) - 0.45)
    if reached:
        reward += 100.0
    elif unsafe:
        reward -= 100.0
    return float(reward)
