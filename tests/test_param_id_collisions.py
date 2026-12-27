"""Exported parameter labels remain unique, even when reprs mimic suffixes."""

import itertools
import unittest

from asv_runner.benchmarks._base import _unique_param_ids
from asv_runner.benchmarks.track import TrackBenchmark


class Label:
    def __init__(self, text):
        self.text = text

    def __repr__(self):
        return self.text


def export(*axes):
    return _unique_param_ids([[Label(text) for text in axis] for axis in axes])


class TestParamIDCollision(unittest.TestCase):
    def test_duplicate_collides_with_first_suffix(self):
        self.assertEqual(export(["x", "x", "x (0)"]), [["x (1)", "x (2)", "x (0)"]])

    def test_duplicate_collides_with_second_suffix(self):
        self.assertEqual(export(["x", "x", "x (1)"]), [["x (0)", "x (2)", "x (1)"]])

    def test_multiple_reserved_names(self):
        self.assertEqual(export(["x (2)", "x", "x (0)", "x", "x"]),
                         [["x (2)", "x (1)", "x (0)", "x (3)", "x (4)"]])

    def test_prior_noncollision_duplicates_unchanged(self):
        self.assertEqual(export(["x", "x", "x (0)", "x (0)"]),
                         [["x (0)", "x (1)", "x (0) (0)", "x (0) (1)"]])

    def test_unique_names_unchanged(self):
        self.assertEqual(export(["x", "x (0)", "y"]), [["x", "x (0)", "y"]])

    def test_plain_duplicates_unchanged(self):
        self.assertEqual(export(["x", "x", "y", "y"]), [["x (0)", "x (1)", "y (0)", "y (1)"]])

    def test_independent_axes(self):
        self.assertEqual(export(["x", "x", "x (0)"], ["x", "x"]),
                         [["x (1)", "x (2)", "x (0)"], ["x (0)", "x (1)"]])

    def test_exhaustive_small_axes_unique_and_legacy_stable(self):
        alphabet = ("x", "x (0)", "x (1)", "x (0) (0)", "y")
        for length in range(1, 6):
            for axis in itertools.product(alphabet, repeat=length):
                result = export(axis)[0]
                self.assertEqual(len(result), len(set(result)), msg=axis)
                counts = {name: axis.count(name) for name in axis}
                seen = {}
                legacy = []
                for name in axis:
                    if counts[name] == 1:
                        legacy.append(name)
                    else:
                        index = seen.get(name, 0)
                        legacy.append("{} ({})".format(name, index))
                        seen[name] = index + 1
                if len(legacy) == len(set(legacy)):
                    self.assertEqual(result, legacy)
                for index, name in enumerate(axis):
                    if counts[name] == 1:
                        self.assertEqual(result[index], name)

    def test_exported_benchmark_labels_and_actual_values(self):
        items = [Label("x"), Label("x"), Label("x (0)")]

        def track_x(item):
            return items.index(item)

        track_x.params = items
        benchmark = TrackBenchmark("m.track_x", track_x, [track_x])
        self.assertEqual(benchmark.params, [["x (1)", "x (2)", "x (0)"]])
        for i in range(len(items)):
            benchmark.set_param_idx(i)
            self.assertEqual(benchmark.do_run(), i)


if __name__ == "__main__":
    unittest.main()
