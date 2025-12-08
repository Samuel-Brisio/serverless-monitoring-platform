import math

def update_moving_average(env, key, new_value, dt=1.0, window_sec=60.0):
    alpha = 1 - math.exp(-dt / window_sec)
    # alpha = 2 / (window_sec + 1)  # alternative smoothing factor

    if key not in env:
        # first sample initializes the average
        env[key] = new_value
    else:
        # exponential moving average update
        env[key] = alpha * new_value + (1 - alpha) * env[key]

    return env[key]