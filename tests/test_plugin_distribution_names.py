import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def discover_plugin(distribution_name):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        package = root / "asv_bench_fixture"
        benchmarks = package / "benchmarks"
        benchmarks.mkdir(parents=True)
        (package / "__init__.py").touch()
        (benchmarks / "__init__.py").touch()
        (benchmarks / "fixture.py").write_text(
            "from asv_runner.benchmarks.track import TrackBenchmark\n"
            "class Fixture(TrackBenchmark): pass\n"
            "export_as_benchmark = [Fixture]\n",
            encoding="utf-8",
        )
        metadata = root / "asv_bench_fixture-1.0.dist-info"
        metadata.mkdir()
        (metadata / "METADATA").write_text(
            f"Metadata-Version: 2.1\nName: {distribution_name}\nVersion: 1.0\n",
            encoding="utf-8",
        )
        repo = Path(__file__).resolve().parents[1]
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(repo), directory]))
        command = (
            "import json; from asv_runner.benchmarks import benchmark_types; "
            "print(json.dumps([c.__name__ for c in benchmark_types "
            "if c.__module__.startswith('asv_bench_fixture.')]))"
        )
        output = subprocess.check_output([sys.executable, "-c", command], env=env)
        return json.loads(output)


class TestPluginDistributionNames(unittest.TestCase):
    def test_hyphenated_distribution(self):
        self.assertEqual(discover_plugin("asv-bench-fixture"), ["Fixture"])

    def test_mixed_distribution_spelling(self):
        self.assertEqual(discover_plugin("asv_bench-fixture"), ["Fixture"])

    def test_existing_underscore_spelling(self):
        self.assertEqual(discover_plugin("asv_bench_fixture"), ["Fixture"])

    def test_unrelated_distribution(self):
        self.assertEqual(discover_plugin("not-a-benchmark-fixture"), [])
