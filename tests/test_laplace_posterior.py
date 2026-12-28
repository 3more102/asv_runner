import math
import unittest

from asv_runner.statistics import LaplacePosterior


class TestLaplacePosterior(unittest.TestCase):
    def test_upper_tail_matches_closed_form(self):
        # For samples [0, 1, 2], normalization of (sum |y-beta|)^-3
        # is 19/108 and the upper tail gives beta = 1 + sqrt(2/(19*(1-q))).
        posterior = LaplacePosterior([0.0, 1.0, 2.0])
        for probability in (
            0.9,
            0.95,
            0.99,
            1 - 1e-8,
            1 - 1e-12,
            1 - 1e-14,
            math.nextafter(1.0, 0.0),
        ):
            with self.subTest(probability=probability):
                expected = 1 + math.sqrt(2 / (19 * (1 - probability)))
                self.assertTrue(
                    math.isclose(posterior.ppf(probability), expected, rel_tol=1e-12)
                )

    def test_nondegenerate_endpoints_are_unbounded(self):
        posterior = LaplacePosterior([0.0, 1.0, 2.0])
        self.assertEqual(posterior.ppf(0), -math.inf)
        self.assertEqual(posterior.ppf(1), math.inf)

    def test_invalid_probability_is_nan(self):
        for samples in ([0.0, 1.0, 2.0], [1.0, 1.0]):
            posterior = LaplacePosterior(samples)
            for probability in (-0.1, 1.1, math.nan):
                with self.subTest(samples=samples, probability=probability):
                    self.assertTrue(math.isnan(posterior.ppf(probability)))

    def test_degenerate_endpoints_remain_at_mle(self):
        posterior = LaplacePosterior([2.0, 2.0, 2.0])
        for probability in (0.0, 0.5, 1.0):
            self.assertEqual(posterior.ppf(probability), 2.0)

    def test_upper_and_lower_tail_symmetry(self):
        posterior = LaplacePosterior([14.0, 16.0, 18.0])
        for probability in (0.95, 0.99, 1 - 1e-12, math.nextafter(1.0, 0.0)):
            with self.subTest(probability=probability):
                lower = posterior.ppf(1 - probability)
                upper = posterior.ppf(probability)
                self.assertTrue(math.isclose(upper - 16, 16 - lower, rel_tol=1e-12))

    def test_central_quantiles_match_cdf(self):
        posterior = LaplacePosterior([0.0, 1.0, 2.0])
        for probability in (0.2, 0.3, 0.5, 0.7, 0.8):
            with self.subTest(probability=probability):
                self.assertAlmostEqual(
                    posterior.cdf(posterior.ppf(probability)), probability
                )
