import unittest

from asv_runner.benchmarks.mark import (
    parameterize,
    parameterize_class_with,
    parameterize_func_with,
)
from asv_runner.benchmarks.track import TrackBenchmark


class EmptyParameterMappingTests(unittest.TestCase):
    def test_functions(self):
        for decorator in (parameterize, parameterize_func_with):
            with self.subTest(decorator=decorator):

                def track_value():
                    return 17

                # Empty mappings overwrite parameter metadata just like nonempty ones.
                track_value.params = [1, 2]
                track_value.param_names = ["unused"]
                self.assertIs(decorator({})(track_value), track_value)
                bench = TrackBenchmark("track_value", track_value, [track_value])
                self.assertEqual(bench.params, [])
                self.assertEqual(bench.param_names, [])
                self.assertFalse(bench.do_setup())
                self.assertEqual(bench.do_run(), 17)

    def test_classes(self):
        for decorator in (parameterize, parameterize_class_with):
            with self.subTest(decorator=decorator):

                class Suite:
                    params = [1, 2]
                    param_names = ["unused"]

                    def track_value(self):
                        return 19

                self.assertIs(decorator({})(Suite), Suite)
                obj = Suite()
                bench = TrackBenchmark(
                    "Suite.track_value", obj.track_value, [obj.track_value, obj]
                )
                self.assertEqual(bench.params, [])
                self.assertEqual(bench.param_names, [])
                self.assertFalse(bench.do_setup())
                self.assertEqual(bench.do_run(), 19)

    def test_nonempty_controls(self):
        @parameterize({"n": [2, 3], "m": [4, 5]})
        def track_product(n, m):
            return n * m

        bench = TrackBenchmark("track_product", track_product, [track_product])
        self.assertEqual(bench.param_names, ["n", "m"])
        bench.set_param_idx(3)
        self.assertEqual(bench.do_run(), 15)
