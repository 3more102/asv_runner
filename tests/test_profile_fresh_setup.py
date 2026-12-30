import pstats
import tempfile
import unittest
from pathlib import Path

from asv_runner.benchmarks.peakmem import PeakMemBenchmark
from asv_runner.benchmarks.track import TrackBenchmark


class TestProfileFreshSetup(unittest.TestCase):
    def test_single_call_benchmark_profile_runs_with_fresh_setup(self):
        class Suite:
            def __init__(self):
                self.history = []

            def setup(self):
                self.data = [1, 2]
                self.history.append("setup")

            def teardown(self):
                self.history.append("teardown")

            def mutate(self):
                self.history.append("run")
                assert self.data == [1, 2]
                return self.data.pop()

        for benchmark_type in (TrackBenchmark, PeakMemBenchmark):
            with self.subTest(benchmark=benchmark_type.__name__):
                suite = Suite()
                benchmark = benchmark_type("Suite.mutate", suite.mutate, [suite])
                with tempfile.TemporaryDirectory() as tmp:
                    profile_path = str(Path(tmp) / "profile")
                    benchmark.do_setup()
                    benchmark.do_run()
                    benchmark.do_profile(profile_path)
                    benchmark.do_teardown()
                    stats = pstats.Stats(profile_path)
                    self.assertTrue(any(key[2] == "mutate" for key in stats.stats))
                    self.assertEqual(
                        suite.history,
                        ["setup", "run", "teardown", "setup", "run", "teardown"],
                    )
