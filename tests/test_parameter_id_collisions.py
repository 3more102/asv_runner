"""Parameter labels must not collide with generated duplicate suffixes."""

import unittest

from asv_runner.benchmarks.track import TrackBenchmark


class Label:
    def __init__(self, label, value):
        self.label = label
        self.value = value

    def __repr__(self):
        return self.label


def track_value(parameter):
    return parameter.value


class TestParameterIds(unittest.TestCase):
    def test_generated_suffixes_skip_reserved_labels(self):
        for labels, expected in [
            (["a", "a", "a (0)"], ["a (1)", "a (2)", "a (0)"]),
            (["a (0)", "a", "a", "a (2)"], ["a (0)", "a (1)", "a (3)", "a (2)"]),
            (
                ["a", "a", "a (0)", "a (0)"],
                ["a (0)", "a (1)", "a (0) (0)", "a (0) (1)"],
            ),
            (["a", "b", "a"], ["a (0)", "b", "a (1)"]),
            (["a", "b"], ["a", "b"]),
        ]:
            with self.subTest(labels=labels):
                values = [Label(label, i) for i, label in enumerate(labels)]
                track_value.params = values
                benchmark = TrackBenchmark("track_value", track_value, [track_value])
                self.assertEqual(benchmark.params, [expected])
                for i in range(len(values)):
                    benchmark.set_param_idx(i)
                    self.assertEqual(benchmark.do_run(), i)
