import unittest

from open_gpias.detection import response_peak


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
