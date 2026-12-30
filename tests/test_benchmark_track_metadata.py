import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from asv_runner.benchmarks.mark import benchmark


def metadata(source):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "fixture"
        root.mkdir()
        (root / "__init__.py").write_text(source, encoding="utf-8")
        script = (
            "import io,json,sys; from asv_runner.discovery import list_benchmarks; "
            "out=io.StringIO(); list_benchmarks(sys.argv[1],out); print(out.getvalue())"
        )
        repo = str(Path(__file__).resolve().parents[1])
        env = dict(os.environ, PYTHONPATH=repo)
        return json.loads(
            subprocess.check_output([sys.executable, "-c", script, str(root)], env=env)
        )


class TestBenchmarkTrackMetadata(unittest.TestCase):
    def test_function_unit_and_type(self):
        result = metadata(
            "from asv_runner.benchmarks.mark import benchmark\n"
            "@benchmark(unit='MB/s', type='throughput')\n"
            "def track_bandwidth(): return 2\n"
        )
        self.assertEqual(
            [(x["unit"], x["type"]) for x in result], [("MB/s", "throughput")]
        )

    def test_class_defaults_and_method_override(self):
        result = metadata(
            "from asv_runner.benchmarks.mark import benchmark\n"
            "@benchmark(unit='bytes',type='memory')\n"
            "class Suite:\n"
            "    def track_one(self): return 1\n"
            "    @benchmark(unit='seconds', type='latency')\n"
            "    def track_two(self): return 2\n"
        )
        self.assertEqual(
            {x["name"].split(".")[-1]: (x["unit"], x["type"]) for x in result},
            {"track_one": ("bytes", "memory"), "track_two": ("seconds", "latency")},
        )

    def test_unknown_attributes_still_rejected(self):
        with self.assertRaisesRegex(TypeError, "Unknown benchmark attribute"):
            benchmark(typo_unit="wrong")

    def test_direct_assignment_preserved(self):
        result = metadata(
            "def track_value(): return 2\n"
            "track_value.unit='m'\ntrack_value.type='distance'\n"
        )
        self.assertEqual([(x["unit"], x["type"]) for x in result], [("m", "distance")])
