"""Tests for the timing command's iteration count arguments."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from asv_runner.timing import _timing


class TestTimingCounts(unittest.TestCase):
    def test_negative_counts_exit_before_running_setup(self):
        with tempfile.TemporaryDirectory() as dirname:
            marker = Path(dirname) / "ran"
            setup = f"open({str(marker)!r}, 'w').close()"
            for option in ("--number", "--repeat"):
                for count in (-1, -5, -100):
                    with self.subTest(option=option, count=count):
                        stderr = io.StringIO()
                        stdout = io.StringIO()
                        if marker.exists():
                            marker.unlink()
                        args = ["--number", "2", "--repeat", "2", "--setup", setup]
                        args.extend([option, str(count), "--json", "pass"])
                        with contextlib.redirect_stderr(
                            stderr
                        ), contextlib.redirect_stdout(stdout):
                            with self.assertRaises(SystemExit) as cm:
                                _timing(args)
                        self.assertEqual(cm.exception.code, 2)
                        self.assertIn(option, stderr.getvalue())
                        self.assertFalse(marker.exists())
                        self.assertEqual(stdout.getvalue(), "")

    def test_zero_auto_and_positive_counts_remain_supported(self):
        for number, repeat in ((0, 2), (3, 0), (3, 2)):
            with self.subTest(number=number, repeat=repeat):
                stdout = io.StringIO()
                with contextlib.redirect_stdout(stdout):
                    _timing(
                        [
                            "--number",
                            str(number),
                            "--repeat",
                            str(repeat),
                            "--json",
                            "pass",
                        ]
                    )
                result = json.loads(stdout.getvalue())
                stats = result["stats"]
                if number:
                    self.assertEqual(stats["number"], number)
                else:
                    self.assertGreater(stats["number"], 0)
                if repeat:
                    self.assertEqual(stats["repeat"], repeat)
                self.assertEqual(stats["repeat"], len(result["samples"]))
                self.assertGreaterEqual(result["result"], 0)
