import unittest

from asv_runner.benchmarks.timeraw import TimerawBenchmark, _normalize_timeraw_env


def timeraw_probe():
    return "pass"


class TestTimerawNormalizedKeys(unittest.TestCase):
    def test_rejects_duplicate_normalized_names_in_either_order(self):
        for env in ({1: "first", "1": "second"}, {"1": "second", 1: "first"}):
            with self.subTest(env=env), self.assertRaisesRegex(ValueError, "duplicate"):
                _normalize_timeraw_env(env)

    def test_benchmark_construction_rejects_ambiguous_environment(self):
        timeraw_probe.env = {1: 2, "1": 3}
        try:
            with self.assertRaisesRegex(ValueError, "duplicate"):
                TimerawBenchmark("timeraw_probe", timeraw_probe, [timeraw_probe])
        finally:
            del timeraw_probe.env

    def test_nonconflicting_values_keep_normalization(self):
        self.assertEqual(
            _normalize_timeraw_env({1: 2, "2": False}), {"1": "2", "2": "False"}
        )
