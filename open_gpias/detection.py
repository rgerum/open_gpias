"""Detection windows for trials aligned by StimulusBackend."""


def stimulus_index(recording_rate):
    """The noise burst occurs 800 ms into the extracted trial."""
    return int(0.8 * recording_rate)


def response_peak(data, recording_rate):
    return max(data[stimulus_index(recording_rate):])
