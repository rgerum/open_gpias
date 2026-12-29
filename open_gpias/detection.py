"""Detection windows for trials aligned by StimulusBackend."""


import numpy as np

from .filtering import filter_acceleration


def stimulus_index(recording_rate):
    """The noise burst occurs 800 ms into the extracted trial."""
    return int(0.8 * recording_rate)


def response_peak(data, recording_rate):
    return max(data[stimulus_index(recording_rate):])


def analyze_trial(axes, config):
    """Return calibrated acceleration and the peak, or NaN for excess movement."""
    rate = config.recordingrate
    # Settings loaded from a configuration file can be strings.
    sensitivity = float(config.acceleration_sensor_sensitivity_v_to_g)
    if not np.isfinite(sensitivity) or sensitivity <= 0:
        raise ValueError("Sensor sensitivity must be positive and finite")
    filtered = filter_acceleration(axes, rate)
    acceleration = np.linalg.norm(filtered / sensitivity, axis=0)
    if max(acceleration[:stimulus_index(rate)]) > float(config.acceleration_threshold):
        return acceleration, np.nan
    return acceleration, response_peak(acceleration, rate)
