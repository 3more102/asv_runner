import math
import unittest

from asv_runner.statistics import LaplacePosterior


class TestLaplacePosteriorPPF(unittest.TestCase):
    def test_non_degenerate_endpoints(self):
        for samples in ([1, 2, 3], [-3, -2, -1], [1, 4], [1, 2, 3, 4]):
            posterior = LaplacePosterior(samples)
            with self.subTest(samples=samples):
                self.assertEqual(posterior.ppf(0), -math.inf)
                self.assertEqual(posterior.ppf(1), math.inf)

    def test_nan_probability(self):
        for samples in ([1, 2, 3], [3, 3, 3]):
            with self.subTest(samples=samples):
                posterior = LaplacePosterior(samples)
                self.assertTrue(math.isnan(posterior.ppf(math.nan)))

    def test_degenerate_and_interior_controls(self):
        posterior = LaplacePosterior([3, 3, 3])
        for p in (0, 0.1, 0.5, 0.9, 1):
            self.assertEqual(posterior.ppf(p), 3)
        for p in (-0.1, 1.1):
            self.assertTrue(math.isnan(posterior.ppf(p)))
        posterior = LaplacePosterior([1, 2, 3])
        for p in (0.01, 0.1, 0.5, 0.9, 0.99):
            self.assertAlmostEqual(posterior.cdf(posterior.ppf(p)), p)
