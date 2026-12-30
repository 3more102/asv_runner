"""Discovery and execution should identify benchmarks by their exported names."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from asv_runner.discovery import _discover  # noqa: E402
from asv_runner.run import _run  # noqa: E402


class TestDiscoveryAliases(unittest.TestCase):
    def test_function_aliases_have_distinct_exported_names(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "benchmarks_alias_fixture"
            root.mkdir()
            (root / "__init__.py").write_text("", encoding="utf-8")
            (root / "suite.py").write_text(
                """
def _implementation():
    return 17

track_first = _implementation
track_second = _implementation

def track_direct():
    return 23

class Suite:
    track_class_alias = staticmethod(_implementation)
""",
                encoding="utf-8",
            )
            listing = root.parent / "discovered.json"
            meta_path = sys.meta_path[:]
            try:
                _discover((str(root), str(listing)))
                rows = json.loads(listing.read_text(encoding="utf-8"))
                names = [row["name"] for row in rows]
                expected = {
                    "suite.track_first": 17,
                    "suite.track_second": 17,
                    "suite.track_direct": 23,
                    "suite.Suite.track_class_alias": 17,
                }
                self.assertEqual(sorted(names), sorted(expected))
                for name, value in expected.items():
                    output = root.parent / "result.json"
                    _run((str(root), name, "{}", "None", str(output)))
                    self.assertEqual(json.loads(output.read_text()), value)
            finally:
                sys.meta_path[:] = meta_path
                for mod in list(sys.modules):
                    if mod == root.name or mod.startswith(root.name + "."):
                        del sys.modules[mod]


if __name__ == "__main__":
    unittest.main()
