import importlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

from asv_runner.discovery import get_benchmark_from_name, list_benchmarks


class TestExactBenchmarkLookup(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name, "lookup_contract_suite")
        self.root.mkdir()
        self.root.joinpath("__init__.py").write_text("")
        self.root.joinpath("bench.py").write_text(
            "def track_original():\n    return 11\n"
            "track_original.benchmark_name = 'bench.track_renamed'\n"
            "def track_replacement():\n    return 22\n"
            "track_replacement.benchmark_name = 'bench.track_original'\n"
            "def track_only_physical():\n    return 33\n"
            "track_only_physical.benchmark_name = 'bench.track_only_logical'\n"
            "class Tasks:\n"
            "    def track_original(self, value):\n        return value + 100\n"
            "    track_original.benchmark_name = 'bench.Tasks.track_renamed'\n"
            "    track_original.params = [1, 2]\n"
            "    def track_replacement(self, value):\n        return value + 200\n"
            "    track_replacement.benchmark_name = 'bench.Tasks.track_original'\n"
            "    track_replacement.params = [3, 4]\n"
        )
        old_path = sys.path[:]
        old_meta_path = sys.meta_path[:]

        def cleanup():
            sys.path[:] = old_path
            sys.meta_path[:] = old_meta_path
            for key in list(sys.modules):
                if key == self.root.name or key.startswith(self.root.name + "."):
                    sys.modules.pop(key)
            importlib.invalidate_caches()

        self.addCleanup(cleanup)

    def test_discovery_roundtrip(self):
        raw = io.StringIO()
        list_benchmarks(str(self.root), raw)
        discovered = {b["name"] for b in json.loads(raw.getvalue())}
        expected = {
            "bench.track_renamed": 11,
            "bench.track_original": 22,
            "bench.track_only_logical": 33,
            "bench.Tasks.track_renamed": 102,
            "bench.Tasks.track_original": 204,
        }
        self.assertEqual(discovered, set(expected))
        for name, value in expected.items():
            with self.subTest(name=name):
                lookup = name + "-1" if ".Tasks." in name else name
                benchmark = get_benchmark_from_name(str(self.root), lookup)
                self.assertEqual(benchmark.name, name)
                self.assertEqual(benchmark.do_run(), value)

    def test_undiscovered_physical_name_not_runnable(self):
        with self.assertRaisesRegex(ValueError, "Could not find benchmark"):
            get_benchmark_from_name(str(self.root), "bench.track_only_physical")
        with self.assertRaisesRegex(ValueError, "Could not find benchmark"):
            get_benchmark_from_name(str(self.root), "bench.Tasks.track_replacement")


if __name__ == "__main__":
    unittest.main()
