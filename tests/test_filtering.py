import unittest

import numpy as np

from open_gpias.filtering import filter_acceleration


class FilterTest(unittest.TestCase):
    def test_frequency_response(self):
        for rate in (1000, 5000, 10000, 100000):
            with self.subTest(rate=rate):
                t = np.arange(rate) / rate
                axes = [np.sin(2 * np.pi * hz * t) for hz in (10, 45, 90)]
                filtered = filter_acceleration(axes, rate)
                # Measure steady-state gain after the startup transient.
                gain = np.sqrt(2 * np.mean(filtered[:, rate // 2:] ** 2, axis=1))
                np.testing.assert_allclose(gain[:2], [1, 1 / np.sqrt(2)], atol=1e-4)
                self.assertLess(gain[2], 0.02)
