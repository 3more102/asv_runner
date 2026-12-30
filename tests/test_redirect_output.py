import subprocess
import sys
import textwrap
import unittest


class TestRedirectOutput(unittest.TestCase):
    def run_code(self, code):
        result = subprocess.run(
            [sys.executable, "-c", textwrap.dedent(code)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_failed_open_releases_saved_descriptors(self):
        self.run_code(
            """
            import os
            import tempfile
            from unittest.mock import patch
            from asv_runner._aux import posix_redirect_output

            opened = []
            real_dup = os.dup
            def track_dup(fd):
                copy = real_dup(fd)
                opened.append(copy)
                return copy

            with tempfile.TemporaryDirectory() as directory:
                with patch("os.dup", side_effect=track_dup):
                    for _ in range(10):
                        try:
                            with posix_redirect_output(
                                os.path.join(directory, "absent", "output"),
                                permanent=False,
                            ):
                                raise AssertionError("unexpected redirect")
                        except FileNotFoundError:
                            pass

            for fd in opened:
                try:
                    os.fstat(fd)
                except OSError:
                    pass
                else:
                    raise AssertionError("saved descriptor leaked")
            """
        )

    def test_partial_dup_failure_releases_first_descriptor(self):
        self.run_code(
            """
            import os
            from unittest.mock import patch
            from asv_runner._aux import posix_redirect_output

            opened = []
            real_dup = os.dup
            def fail_second(fd):
                if opened:
                    raise OSError("dup failed")
                copy = real_dup(fd)
                opened.append(copy)
                return copy

            with patch("os.dup", side_effect=fail_second):
                try:
                    with posix_redirect_output(permanent=False):
                        raise AssertionError("unexpected redirect")
                except OSError as exc:
                    assert str(exc) == "dup failed"

            try:
                os.fstat(opened[0])
            except OSError:
                pass
            else:
                raise AssertionError("saved descriptor leaked")
            """
        )

    def test_success_and_body_exception_restore_streams(self):
        self.run_code(
            """
            import os
            import sys
            import tempfile
            from pathlib import Path
            from asv_runner._aux import posix_redirect_output

            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "output"
                before = [os.fstat(fd) for fd in (1, 2)]
                try:
                    with posix_redirect_output(str(path), permanent=False):
                        print("one")
                        print("two", file=sys.stderr)
                        raise ValueError("failure in body")
                except ValueError as exc:
                    assert str(exc) == "failure in body"

                assert set(path.read_text().splitlines()) == {"one", "two"}
                assert [os.fstat(fd) for fd in (1, 2)] == before
            """
        )
