def aircraft_status(state, mission, steps, max_episode_steps):
    reached = mission.completed
    unsafe = (
        (state.altitude_m <= 0.0 and steps > 1)
        or state.fuel_kg <= 0.0
        or state.alpha_deg >= 15.0
    )
    terminated = reached or unsafe
    return terminated, steps >= max_episode_steps and not terminated, reached, unsafe
