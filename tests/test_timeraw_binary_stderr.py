import contextlib
import io
import unittest

from asv_runner.benchmarks.timeraw import _SeparateProcessTimer


class TestTimerawBinaryStderr(unittest.TestCase):
    def test_invalid_utf8_failure_preserves_diagnostic(self):
        statement = "import os; os.write(2, bytes([255, 254, 65])); raise SystemExit(1)"
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaisesRegex(
                RuntimeError, "Subprocess failed: \ufffd\ufffdA"
            ):
                _SeparateProcessTimer(lambda: statement).timeit(1)
        self.assertEqual(stderr.getvalue(), "\ufffd\ufffdA")

    def test_valid_utf8_failure(self):
        statement = "import os; os.write(2, bytes([195, 169])); raise SystemExit(1)"
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaisesRegex(RuntimeError, "Subprocess failed: é"):
                _SeparateProcessTimer(lambda: statement).timeit(1)
        self.assertEqual(stderr.getvalue(), "é")

    def test_success_with_binary_stderr(self):
        statement = "import os; os.write(2, bytes([233]))"
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            self.assertGreaterEqual(
                _SeparateProcessTimer(lambda: statement).timeit(1), 0
            )
        self.assertEqual(stderr.getvalue(), "\ufffd")
