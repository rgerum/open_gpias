import unittest
from types import SimpleNamespace

import numpy as np

from open_gpias.detection import analyze_trial, calibration_settings, response_peak


class DetectionTest(unittest.TestCase):
    def test_peak_starts_at_noise_burst(self):
        for rate, onset in [(10000, 8000), (5000, 4000)]:
            with self.subTest(rate=rate):
                data = [0.0] * int(0.95 * rate)
                data[onset - 1] = 0.3
                data[onset] = 0.1
                self.assertEqual(response_peak(data, rate), 0.1)
                data[-1] = 0.2
                self.assertEqual(response_peak(data, rate), 0.2)

    def test_configured_sensitivity_scales_trace_and_peak(self):
        axes = np.zeros((3, 9500))
        axes[0, 8000:] = 0.18
        axes[2, 8000:] = 0.24
        config = SimpleNamespace(recordingrate=10000, acceleration_threshold="0.05",
                                 acceleration_sensor_sensitivity_v_to_g="0.6")
        trace, peak = analyze_trial(axes, config)
        self.assertAlmostEqual(trace[-1], 0.5, places=4)
        self.assertEqual(peak, trace[8000:].max())
        config.acceleration_sensor_sensitivity_v_to_g = 0.3
        default_trace, default_peak = analyze_trial(axes, config)
        np.testing.assert_allclose(default_trace, 2 * trace)
        self.assertAlmostEqual(default_peak, 2 * peak)

    def test_rejected_trial_retains_trace_and_returns_nan(self):
        axes = np.zeros((3, 9500))
        axes[1, 2000:4000] = 0.03
        config = SimpleNamespace(recordingrate=10000, acceleration_threshold="0.05",
                                 acceleration_sensor_sensitivity_v_to_g="0.3")
        trace, peak = analyze_trial(axes, config)
        self.assertTrue(np.isnan(peak))
        self.assertTrue(np.isfinite(trace).all())
        config.acceleration_sensor_sensitivity_v_to_g = 0.9
        _, peak = analyze_trial(axes, config)
        self.assertTrue(np.isfinite(peak))

    def test_invalid_calibration_settings(self):
        for sensitivity, threshold in [("", 0.05), (0, 0.05), ("inf", 0.05),
                                       (0.3, "nan"), (0.3, -1)]:
            with self.subTest(sensitivity=sensitivity, threshold=threshold):
                config = SimpleNamespace(acceleration_sensor_sensitivity_v_to_g=sensitivity,
                                         acceleration_threshold=threshold)
                with self.assertRaises(ValueError):
                    calibration_settings(config)
