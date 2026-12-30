import itertools
import sys
import unittest

from asv_runner.benchmarks._base import Benchmark


class TestParamIndex(unittest.TestCase):
    def test_mixed_radix_order(self):
        axes = [["a", "b"], [3, 4, 5], [None], ["x", "y"]]
        bench = Benchmark("ordinary", lambda: None, [])
        bench._params = axes
        for i, expected in enumerate(itertools.product(*axes)):
            with self.subTest(i=i):
                bench.set_param_idx(i)
                self.assertEqual(bench._current_params, expected)

    def test_large_valid_index(self):
        # The product has 2**N combinations but only 2*N stored values.
        n = sys.maxsize.bit_length() + 3
        bench = Benchmark("large", lambda: None, [])
        bench._params = [[0, 1] for _ in range(n)]
        for i in (sys.maxsize - 1 + 2, 1 << (n - 1), (1 << n) - 1):
            with self.subTest(i=i):
                bench.set_param_idx(i)
                expected = tuple(int(b) for b in f"{i:0{n}b}")
                self.assertEqual(bench._current_params, expected)

    def test_invalid_preserves_previous_selection(self):
        bench = Benchmark("invalid", lambda: None, [])
        for axes in ([], [[1, 2]], [[1, 2], []]):
            bench._params = axes
            bench._current_params = ("previous",)
            total = 1
            for axis in axes:
                total *= len(axis)
            for i in (-1, total, sys.maxsize + 1):
                with self.subTest(axes=axes, i=i):
                    with self.assertRaises(ValueError):
                        bench.set_param_idx(i)
                    self.assertEqual(bench._current_params, ("previous",))

    def test_no_axes(self):
        bench = Benchmark("empty", lambda: None, [])
        bench.set_param_idx(0)
        self.assertEqual(bench._current_params, ())
