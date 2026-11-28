try:
    from gymnasium import spaces
except ImportError:
    spaces = None


def make_spaces(observation_size):
    if spaces is None:
        return None, None
    return spaces.Box(-1.0, 1.0, shape=(2,), dtype=float), spaces.Box(
        -1.0, 1.0, shape=(observation_size,), dtype=float
    )
