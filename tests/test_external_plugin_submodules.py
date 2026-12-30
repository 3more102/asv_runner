import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def _external_plugin_names(tmp_path, missing_optional):
    package = tmp_path / "asv_bench_fixture"
    benchmarks = package / "benchmarks"
    benchmarks.mkdir(parents=True)
    (package / "__init__.py").touch()
    (benchmarks / "__init__.py").touch()
    metadata = tmp_path / "asv_bench_fixture-1.0.dist-info"
    metadata.mkdir()
    (metadata / "METADATA").write_text(
        "Metadata-Version: 2.1\nName: asv_bench_fixture\nVersion: 1.0\n",
        encoding="utf-8",
    )
    for module, cls in (("a_first", "First"), ("c_last", "Last")):
        (benchmarks / (module + ".py")).write_text(
            f"from asv_runner.benchmarks.track import TrackBenchmark\n"
            f"class {cls}(TrackBenchmark): pass\nexport_as_benchmark = [{cls}]\n",
            encoding="utf-8",
        )
    if missing_optional == "NotRequired":
        source = (
            "from asv_runner.benchmarks._exceptions import NotRequired\n"
            "raise NotRequired('optional dependency')\n"
        )
    elif missing_optional == "ImportError":
        source = "raise ImportError('optional dependency')\n"
    else:
        source = (
            "from asv_runner.benchmarks.track import TrackBenchmark\n"
            "class Middle(TrackBenchmark): pass\nexport_as_benchmark = [Middle]\n"
        )
    (benchmarks / "b_optional.py").write_text(source, encoding="utf-8")
    root = str(Path(__file__).resolve().parents[1])
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([root, str(tmp_path)]))
    script = (
        "import json; from asv_runner.benchmarks import benchmark_types; "
        "print(json.dumps([c.__name__ for c in benchmark_types "
        "if c.__module__.startswith('asv_bench_fixture.')]))"
    )
    actual = json.loads(
        subprocess.check_output([sys.executable, "-c", script], env=env)
    )
    expected = ["First", "Last"] if missing_optional else ["First", "Middle", "Last"]
    return actual, expected


class TestExternalPluginSubmodules(unittest.TestCase):
    def test_not_required_does_not_hide_siblings(self):
        self.check_plugin("NotRequired")

    def test_import_error_does_not_hide_siblings(self):
        self.check_plugin("ImportError")

    def test_normal_plugins_still_discovered(self):
        self.check_plugin(None)

    def check_plugin(self, error):
        with tempfile.TemporaryDirectory() as tmp:
            actual, expected = _external_plugin_names(Path(tmp), error)
        self.assertEqual(actual, expected)
