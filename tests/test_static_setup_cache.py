"""Class-scoped static setup hooks belong to benchmark execution, not cache."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from asv_runner.run import _run  # noqa: E402
from asv_runner.setup_cache import _setup_cache  # noqa: E402


class TestStaticSetupCache(unittest.TestCase):
    def test_static_class_setup_scope(self):
        for decorator, signature in (
            ("staticmethod", "*args"),
            ("classmethod", "cls, *args"),
        ):
            with self.subTest(decorator=decorator), tempfile.TemporaryDirectory() as td:
                root = Path(td) / "benchmarks_cache_scope"
                root.mkdir()
                (root / "__init__.py").write_text("")
                (root / "suite.py").write_text(
                    f"""
events = []

def setup(*args):
    events.append('module')

class Suite:
    @{decorator}
    def setup({signature}):
        events.append('class')
    @staticmethod
    def setup_cache():
        events.append('cache')
        return None
    def track_events(self):
        return events[:]
""",
                    encoding="utf-8",
                )
                old_cwd = os.getcwd()
                meta_path = sys.meta_path[:]
                try:
                    os.chdir(td)
                    name = "suite.Suite.track_events"
                    _setup_cache((str(root), name, "{}"))
                    module = sys.modules[root.name + ".suite"]
                    self.assertEqual(module.events, ["module", "cache"])
                    result_file = root.parent / "result.json"
                    _run((str(root), name, "{}", "None", str(result_file)))
                    self.assertEqual(
                        json.loads(result_file.read_text()),
                        ["module", "cache", "module", "class"],
                    )
                finally:
                    os.chdir(old_cwd)
                    sys.meta_path[:] = meta_path
                    for mod in list(sys.modules):
                        if mod == root.name or mod.startswith(root.name + "."):
                            del sys.modules[mod]


if __name__ == "__main__":
    unittest.main()
