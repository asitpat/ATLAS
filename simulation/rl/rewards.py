def waypoint_reward(
    previous_distance,
    distance,
    *,
    reach_radius_m,
    fuel_burn_kg_s,
    timestep_s,
    reached=False,
    unsafe=False,
):
    reward = (previous_distance - distance) / max(reach_radius_m, 1.0) - 0.01
    reward -= 0.001 * fuel_burn_kg_s * timestep_s
    if reached:
        reward += 100.0
    elif unsafe:
        reward -= 100.0
    return float(reward)
