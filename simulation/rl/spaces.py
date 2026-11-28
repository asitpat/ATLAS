try:
    from gymnasium import spaces
    import numpy as np
except ImportError:
    spaces = None
    np = None


def make_spaces(observation_size):
    if spaces is None:
        return None, None
    return spaces.Box(-1.0, 1.0, shape=(2,), dtype=np.float32), spaces.Box(
        -1.0, 1.0, shape=(observation_size,), dtype=np.float32
    )
