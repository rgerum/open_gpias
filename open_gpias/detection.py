"""Detection windows for trials aligned by StimulusBackend."""


import numpy as np

from .filtering import filter_acceleration


def stimulus_index(recording_rate):
    """The noise burst occurs 800 ms into the extracted trial."""
    return int(0.8 * recording_rate)


def response_peak(data, recording_rate):
    return max(data[stimulus_index(recording_rate):])


def calibration_settings(config):
    """Parse and validate the sensor settings before recording or analysis."""
    try:
        sensitivity = float(config.acceleration_sensor_sensitivity_v_to_g)
        threshold = float(config.acceleration_threshold)
    except (TypeError, ValueError):
        raise ValueError("Enter numeric values for sensor sensitivity and acceleration threshold.") from None
    if not np.isfinite(sensitivity) or sensitivity <= 0:
        raise ValueError("Sensor sensitivity must be positive and finite (V/g).")
    if not np.isfinite(threshold) or threshold < 0:
        raise ValueError("Acceleration threshold must be nonnegative and finite (g).")
    return sensitivity, threshold


def analyze_trial(axes, config):
    """Return calibrated acceleration and the peak, or NaN for excess movement."""
    rate = config.recordingrate
    sensitivity, threshold = calibration_settings(config)
    filtered = filter_acceleration(axes, rate)
    acceleration = np.linalg.norm(filtered / sensitivity, axis=0)
    if max(acceleration[:stimulus_index(rate)]) > threshold:
        return acceleration, np.nan
    return acceleration, response_peak(acceleration, rate)
