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


class TestResultSerialization(unittest.TestCase):
    def test_failed_tracking_result_does_not_publish_partial_json(self):
        for existing in (False, True):
            with tempfile.TemporaryDirectory() as dirname:
                with self.subTest(existing=existing):
                    root = Path(dirname)
                    suite = root / (
                        "bench_invalid_existing" if existing else "bench_invalid_new"
                    )
                    suite.mkdir()
                    (suite / "__init__.py").write_text(
                        "def track_value():\n"
                        '    return {"first": [1, 2], "invalid": {1, 2}}\n'
                    )
                    result = root / "result.json"
                    original = b'{"previous": 42}\n'
                    if existing:
                        result.write_bytes(original)
                    with self.assertRaises(TypeError):
                        _run((str(suite), "track_value", "{}", "None", str(result)))
                    if existing:
                        self.assertEqual(result.read_bytes(), original)
                    else:
                        self.assertFalse(result.exists())

    def test_valid_tracking_result_is_still_published(self):
        with tempfile.TemporaryDirectory() as dirname:
            root = Path(dirname)
            suite = root / "bench_valid"
            suite.mkdir()
            (suite / "__init__.py").write_text(
                'def track_value():\n    return {"first": [1, 2], "text": "ok"}\n'
            )
            result = root / "result.json"
            result.write_text("prior")
            _run((str(suite), "track_value", "{}", "None", str(result)))
            self.assertEqual(
                result.read_text(), json.dumps({"first": [1, 2], "text": "ok"})
            )
