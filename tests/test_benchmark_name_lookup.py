"""Discovery and execution must agree on a benchmark's explicit name."""

import json
import os
import pickle
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class TestBenchmarkNameLookup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.suite = self.work / "suite"
        self.suite.mkdir()
        (self.suite / "__init__.py").write_text("", encoding="utf-8")
        self.env = dict(os.environ, PYTHONPATH=str(ROOT))

    def write_benchmarks(self, source, filename="measure.py"):
        (self.suite / filename).write_text(
            textwrap.dedent(source), encoding="utf-8"
        )

    def invoke(self, module, function, *args, check=True):
        # Use the same runner entry points as asv, in separate fresh processes.
        code = (
            f"from asv_runner.{module} import {function}; "
            f"import sys; {function}(tuple(sys.argv[1:]))"
        )
        result = subprocess.run(
            [sys.executable, "-c", code, str(self.suite), *args],
            cwd=self.work,
            env=self.env,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if check:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def discovery(self):
        self.invoke("discovery", "_discover", "benchmarks.json")
        return {
            item["name"]: item
            for item in json.loads((self.work / "benchmarks.json").read_text())
        }

    def run_benchmark(self, name):
        self.invoke("run", "_run", name, "{}", "None", "result.json")
        return json.loads((self.work / "result.json").read_text())

    def assert_unknown(self, name):
        result = self.invoke(
            "run", "_run", name, "{}", "None", "result.json", check=False
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f"Could not find benchmark '{name}'", result.stderr)
        self.assertFalse((self.work / "result.json").exists())

    def test_function_name_collision_runs_discovered_callable(self):
        self.write_benchmarks('''
            def track_a():
                return "A"
            track_a.benchmark_name = "measure.track_b"

            def track_b():
                return "B"
            track_b.benchmark_name = "measure.track_a"
        ''')
        self.assertEqual(set(self.discovery()), {"measure.track_a", "measure.track_b"})
        self.assertEqual(self.run_benchmark("measure.track_a"), "B")
        self.assertEqual(self.run_benchmark("measure.track_b"), "A")

    def test_class_name_collision_runs_discovered_method(self):
        self.write_benchmarks('''
            class Benchmarks:
                def track_a(self):
                    return 100
                track_a.benchmark_name = "measure.Benchmarks.track_b"

                def track_b(self):
                    return 200
                track_b.benchmark_name = "measure.Benchmarks.track_a"
        ''')
        self.assertEqual(
            set(self.discovery()),
            {"measure.Benchmarks.track_a", "measure.Benchmarks.track_b"},
        )
        self.assertEqual(self.run_benchmark("measure.Benchmarks.track_a"), 200)
        self.assertEqual(self.run_benchmark("measure.Benchmarks.track_b"), 100)

    def test_stale_source_name_is_not_a_benchmark_id(self):
        self.write_benchmarks('''
            def track_original():
                return 123
            track_original.benchmark_name = "custom.track_new"
        ''')
        self.assertEqual(set(self.discovery()), {"custom.track_new"})
        self.assert_unknown("measure.track_original")

    def test_parameter_index_used_on_discovered_callable(self):
        self.write_benchmarks('''
            def track_original(value):
                return value
            track_original.params = [10, 20]
            track_original.benchmark_name = "custom.track_other"

            def track_chosen(value):
                return value
            track_chosen.params = [30, 40]
            track_chosen.benchmark_name = "measure.track_original"
        ''')
        found = self.discovery()
        self.assertEqual(found["measure.track_original"]["params"], [["30", "40"]])
        self.assertEqual(self.run_benchmark("measure.track_original-0"), 30)
        self.assertEqual(self.run_benchmark("measure.track_original-1"), 40)

    def test_setup_cache_and_run_resolve_same_discovered_callable(self):
        self.write_benchmarks('''
            def old_cache():
                return [11]

            def new_cache():
                return [42]

            def track_original(cache):
                return ["old", cache]
            track_original.setup_cache = old_cache
            track_original.benchmark_name = "custom.track_other"

            def track_chosen(cache):
                return ["new", cache]
            track_chosen.setup_cache = new_cache
            track_chosen.benchmark_name = "measure.track_original"
        ''')
        found = self.discovery()
        self.assertIn("measure.track_original", found)
        self.invoke("setup_cache", "_setup_cache", "measure.track_original", "{}")
        # Read only the pickle created in this synthetic test by the runner.
        with (self.work / "cache.pickle").open("rb") as stream:
            self.assertEqual(pickle.load(stream), [42])
        self.assertEqual(self.run_benchmark("measure.track_original"), ["new", [42]])

    def test_uncollided_name_and_ordinary_names(self):
        self.write_benchmarks('''
            def track_regular():
                return 1

            def track_original():
                return 2
            track_original.benchmark_name = "custom.track_new"

            class Benchmarks:
                def track_regular(self):
                    return 3
        ''')
        expected = {
            "measure.track_regular": 1,
            "custom.track_new": 2,
            "measure.Benchmarks.track_regular": 3,
        }
        self.assertEqual(set(self.discovery()), set(expected))
        for name, value in expected.items():
            self.assertEqual(self.run_benchmark(name), value)

    def test_ordinary_fast_path_does_not_import_unrelated_modules(self):
        self.write_benchmarks('''
            def track_regular():
                return 1
        ''')
        self.write_benchmarks('''
            raise RuntimeError("unrelated module must not be imported")
        ''', filename="unrelated.py")
        self.assertEqual(self.run_benchmark("measure.track_regular"), 1)

    def test_nonexistent_ordinary_benchmark_still_rejected(self):
        self.write_benchmarks('''
            def track_regular():
                return 1
        ''')
        self.assert_unknown("measure.track_missing")


if __name__ == "__main__":
    unittest.main()
