"""Verify display metadata during actual benchmark discovery."""

import io
import json
import tempfile
import unittest
from pathlib import Path

from asv_runner.discovery import list_benchmarks


class TestPrettyName(unittest.TestCase):
    def test_discovery_inherits_display_name(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "pretty_name_test_benchmarks"
            root.mkdir()
            (root / "__init__.py").write_text(
                "from asv_runner.benchmarks.mark import benchmark\n"
                "pretty_name = 'Module label'\n"
                "@benchmark(pretty_name='Class label')\n"
                "class Suite:\n"
                "    def track_inherited(self): return 1\n"
                "    @benchmark(pretty_name='Method label')\n"
                "    def track_override(self): return 2\n"
                "    @benchmark(pretty_name=None)\n"
                "    def track_clear(self): return 3\n"
                "def track_module(): return 4\n"
                "@benchmark(pretty_name='Function label')\n"
                "def track_func(): return 5\n"
            )
            result = io.StringIO()
            list_benchmarks(str(root), result)
            labels = {
                entry["name"]: entry.get("pretty_name")
                for entry in json.loads(result.getvalue())
            }
            self.assertEqual(
                labels,
                {
                    "Suite.track_inherited": "Class label",
                    "Suite.track_override": "Method label",
                    "Suite.track_clear": "Class label",
                    "track_module": "Module label",
                    "track_func": "Function label",
                },
            )
