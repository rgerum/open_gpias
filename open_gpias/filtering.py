"""Signal processing shared by live measurements and amplitude exports."""

from scipy.signal import butter, sosfilt


def filter_acceleration(axes, recording_rate):
    """Apply a causal sixth-order 45 Hz low-pass filter to each sensor axis."""
    # Second-order sections keep the filter stable at high recording rates.
    sections = butter(6, 45, fs=recording_rate, output="sos")
    return sosfilt(sections, axes, axis=-1)
