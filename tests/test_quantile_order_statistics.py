"""Regression tests for quantiles lying exactly on a sample."""

import math
import unittest

from asv_runner.statistics import quantile, quantile_ci


class TestQuantileOrderStatistics(unittest.TestCase):
    def test_selects_exact_order_statistic(self):
        cases = [
            ([1.5, math.inf], 0.0, 1.5),
            ([math.inf, 2.0, 1.0], 0.5, 2.0),
            ([math.inf, math.inf], 0.0, math.inf),
            ([-math.inf, -math.inf], 0.0, -math.inf),
            ([math.inf, 5.0, 3.0, 1.0, -math.inf], 0.75, 5.0),
            ([2**55 + 1, 2**55 + 2, 2**55 + 3], 0.5, 2**55 + 2),
        ]
        for values, q, expected in cases:
            with self.subTest(values=values, q=q):
                self.assertEqual(quantile(values, q), expected)

    def test_quantile_ci_selects_finite_median(self):
        median, _ = quantile_ci([1.0, 2.0, math.inf], 0.5)
        self.assertEqual(median, 2.0)

    def test_interpolation_and_endpoint_controls(self):
        self.assertEqual(quantile([3.0, 1.0], 0.25), 1.5)
        self.assertEqual(quantile([3.0, 1.0], 1.0), 3.0)
        self.assertEqual(quantile([math.inf], 0.0), math.inf)
        self.assertEqual(quantile([1.0, math.inf], 0.5), math.inf)
        self.assertEqual(quantile([-math.inf, 1.0], 0.5), -math.inf)
        with self.assertRaises(ValueError):
            quantile([1.0], -0.5)
