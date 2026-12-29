"""The dictionary passed to parameterize defines one axis per key."""

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

from asv_runner.discovery import list_benchmarks
from asv_runner.run import _run

_SUITE = """
from asv_runner.benchmarks.mark import parameterize_func_with, parameterize_class_with
from asv_runner.benchmarks.mark import parameterize

@parameterize_func_with({"shape": [(2, 3), (5, 7)]})
def track_tuple(shape):
    return shape[0] * shape[1]

@parameterize({"shape": [[2, 3], [5, 7]]})
def track_list(shape):
    return shape[0] * shape[1]

@parameterize_class_with({"shape": [(2, 3), (5, 7)]})
class Suite:
    def track_area(self, shape):
        return shape[0] * shape[1]

@parameterize({"size": [2, 5]})
def track_scalar(size):
    return size * 2

@parameterize({"shape": [(2, 3), (5, 7)], "scale": [1, 2]})
def track_multi(shape, scale):
    return shape[0] * shape[1] * scale
"""


class TestParameterizeAxis(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / Path(self.directory.name).name
        self.root.mkdir()
        (self.root / "__init__.py").touch()
        (self.root / "bench.py").write_text(_SUITE, encoding="utf-8")
        self.addCleanup(self._cleanup_imports, list(sys.meta_path))

    def _cleanup_imports(self, meta_path):
        sys.meta_path[:] = meta_path
        for name in list(sys.modules):
            if name == self.root.name or name.startswith(self.root.name + "."):
                del sys.modules[name]

    def _check_discovery_and_run(self, name, param_names, expected_params, results):
        buffer = io.StringIO()
        list_benchmarks(str(self.root), buffer)
        found = {bench["name"]: bench for bench in json.loads(buffer.getvalue())}
        benchmark = found[name]
        self.assertEqual(benchmark["param_names"], param_names)
        self.assertEqual(benchmark["params"], expected_params)
        for index, expected in enumerate(results):
            result_path = self.root.parent / "result.json"
            _run((str(self.root), f"{name}-{index}", "{}", "None", str(result_path)))
            self.assertEqual(json.loads(result_path.read_text()), expected)

    def test_one_tuple_axis(self):
        self._check_discovery_and_run(
            "bench.track_tuple", ["shape"], [["(2, 3)", "(5, 7)"]], [6, 35]
        )

    def test_one_list_axis(self):
        self._check_discovery_and_run(
            "bench.track_list", ["shape"], [["[2, 3]", "[5, 7]"]], [6, 35]
        )

    def test_one_class_axis(self):
        self._check_discovery_and_run(
            "bench.Suite.track_area", ["shape"], [["(2, 3)", "(5, 7)"]], [6, 35]
        )

    def test_scalar_and_multiple_axes(self):
        self._check_discovery_and_run(
            "bench.track_scalar", ["size"], [["2", "5"]], [4, 10]
        )
        self._check_discovery_and_run(
            "bench.track_multi",
            ["shape", "scale"],
            [["(2, 3)", "(5, 7)"], ["1", "2"]],
            [6, 12, 35, 70],
        )
