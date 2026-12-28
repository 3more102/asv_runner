"""Numerical regression tests for binomial probability calculation."""

import math
import unittest
from decimal import Decimal, localcontext

from asv_runner.statistics import binom_pmf


class TestBinomialProbability(unittest.TestCase):
    def test_zero_successes_with_tiny_probability(self):
        # A rounded binary64 (1-p) may be exactly 1, or lose enough
        # precision to accumulate noticeable error over many trials.
        with localcontext() as ctx:
            ctx.prec = 70
            for n, p in (
                (10**17, 1e-17),
                (10**16, 1e-16),
                (10**12, 1e-12),
                (10**6, 1e-12),
            ):
                with self.subTest(n=n, p=p):
                    expected = float((1 - Decimal.from_float(p)) ** n)
                    actual = binom_pmf(n, 0, p)
                    self.assertTrue(math.isclose(actual, expected, rel_tol=1e-14))

    def test_moderate_probabilities_match_direct_formula(self):
        # Independent direct formula avoids using the same log-gamma
        # implementation as the function being tested.
        with localcontext() as ctx:
            ctx.prec = 70
            for n in (1, 5, 16, 40):
                for p in (1e-6, 0.125, 0.5, 0.875, 0.999999):
                    dp = Decimal.from_float(p)
                    for k in range(n + 1):
                        with self.subTest(n=n, k=k, p=p):
                            coefficient = math.factorial(n) // (
                                math.factorial(k) * math.factorial(n - k)
                            )
                            expected = float(
                                Decimal(coefficient) * dp**k * (1 - dp) ** (n - k)
                            )
                            self.assertTrue(
                                math.isclose(
                                    binom_pmf(n, k, p), expected, rel_tol=1e-12
                                )
                            )

    def test_boundary_cases(self):
        for n, k, p, expected in (
            (5, 0, 0.0, 1.0),
            (5, 1, 0.0, 0.0),
            (5, 5, 1.0, 1.0),
            (5, 4, 1.0, 0.0),
            (5, -1, 0.5, 0.0),
            (5, 6, 0.5, 0.0),
        ):
            with self.subTest(n=n, k=k, p=p):
                self.assertEqual(binom_pmf(n, k, p), expected)
