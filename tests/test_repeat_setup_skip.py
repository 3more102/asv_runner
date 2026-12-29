"""Regression: a skipped repeated setup must stop the timing benchmark."""

import json
import math
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

_ROOT = str(Path(__file__).resolve().parents[1])


class TestRepeatSetupSkip(unittest.TestCase):
    def run_fixture(self, number, skip_at):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            suite = root / "benchmarks"
            suite.mkdir()
            (suite / "__init__.py").write_text(
                textwrap.dedent(
                    f"""
                    from pathlib import Path

                    class Suite:
                        repeat = 4
                        warmup_time = 0
                        sample_time = 0
                        min_run_count = 1
                        rounds = 1
                        number = {number}

                        def __init__(self):
                            self.calls = 0
                            self.ready = False

                        def record(self, event):
                            with Path("events.txt").open("a") as out:
                                out.write(event + "\\n")

                        def setup(self):
                            self.calls += 1
                            self.ready = False
                            self.record("setup")
                            if self.calls == {skip_at}:
                                self.record("skip")
                                raise NotImplementedError("fixture unavailable")
                            self.ready = True

                        def time_work(self):
                            self.record("run" if self.ready else "invalid-run")

                        def teardown(self):
                            self.record("teardown")
                            self.ready = False
                    """
                ),
                encoding="utf-8",
            )
            result = root / "result.json"
            profile = root / "profile.prof"
            args = [str(suite), "Suite.time_work", "{}", str(profile), str(result)]
            env = dict(os.environ, PYTHONPATH=_ROOT)
            completed = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import sys; from asv_runner.run import _run; _run(sys.argv[1:])",
                    *args,
                ],
                cwd=directory,
                env=env,
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            return (
                json.loads(result.read_text(encoding="utf-8")),
                (root / "events.txt").read_text(encoding="utf-8").splitlines(),
                profile.exists(),
            )

    def test_skip_at_first_setup(self):
        result, events, profiled = self.run_fixture(1, 1)
        self.assertTrue(math.isnan(result))
        self.assertEqual(events, ["setup", "skip", "teardown"])
        self.assertFalse(profiled)

    def test_skip_after_first_setup(self):
        for number in (0, 1, 3):
            with self.subTest(number=number):
                result, events, profiled = self.run_fixture(number, 2)
                self.assertEqual(
                    events, ["setup", "run", "teardown", "setup", "skip", "teardown"]
                )
                self.assertTrue(math.isnan(result))
                self.assertFalse(profiled)

    def test_skip_during_explicit_batch(self):
        result, events, profiled = self.run_fixture(4, 3)
        self.assertEqual(
            events,
            [
                "setup",
                "run",
                "teardown",
                "setup",
                "run",
                "teardown",
                "setup",
                "skip",
                "teardown",
            ],
        )
        self.assertTrue(math.isnan(result))
        self.assertFalse(profiled)

    def test_successful_repeated_setup_is_unchanged(self):
        result, events, profiled = self.run_fixture(3, -1)
        self.assertTrue(profiled)
        self.assertEqual(result["number"], 3)
        self.assertEqual(len(result["samples"]), 4)
        self.assertEqual(events.count("run"), 13)  # 12 timed calls + profile
        self.assertNotIn("invalid-run", events)
        self.assertNotIn("skip", events)


if __name__ == "__main__":
    unittest.main()
