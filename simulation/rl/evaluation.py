def rollout(env, policy, *, max_steps=None):
    observation, _ = env.reset()
    records = []
    for _ in range(max_steps or env.config.max_episode_steps):
        action = policy(observation)
        observation, reward, terminated, truncated, info = env.step(action)
        records.append(
            {"observation": observation, "action": action, "reward": reward, **info}
        )
        if terminated or truncated:
            break
    return records
