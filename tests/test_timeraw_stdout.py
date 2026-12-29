"""Regression tests for separating timeraw results from benchmark output."""

import contextlib
import io
import math
import unittest

from asv_runner.benchmarks.timeraw import _SeparateProcessTimer


class TestTimerawStdout(unittest.TestCase):
    def test_printing_in_setup_and_statement(self):
        timer = _SeparateProcessTimer(
            lambda: ("print('sample', end='')", "print('setup')")
        )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            seconds = timer.timeit(3)
        self.assertTrue(math.isfinite(seconds) and seconds >= 0)
        self.assertEqual(output.getvalue(), "setup\nsamplesamplesample")

    def test_numeric_and_exit_output(self):
        # Do not mistake any user message, even a number, for the result.
        timer = _SeparateProcessTimer(
            lambda: (
                "print(42)",
                "import atexit; atexit.register(lambda: print(99))",
            )
        )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            seconds = timer.timeit(2)
        self.assertTrue(math.isfinite(seconds) and seconds >= 0)
        self.assertEqual(output.getvalue(), "42\n42\n99\n")

    def test_failure_stdout_still_forwarded(self):
        timer = _SeparateProcessTimer(
            lambda: "print('before error'); raise RuntimeError('benchmark failed')"
        )
        output = io.StringIO()
        errors = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            with self.assertRaisesRegex(RuntimeError, "benchmark failed"):
                timer.timeit(1)
        self.assertEqual(output.getvalue(), "before error\n")
        self.assertIn("benchmark failed", errors.getvalue())

    def test_quiet_benchmark_has_no_output(self):
        timer = _SeparateProcessTimer(lambda: "pass")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            seconds = timer.timeit(4)
        self.assertTrue(math.isfinite(seconds) and seconds >= 0)
        self.assertEqual(output.getvalue(), "")
