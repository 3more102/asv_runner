"""Regression checks for structural collisions in alternate benchmark hashes."""

import importlib.util
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from asv_runner.benchmarks._base import code_fingerprint
from asv_runner.benchmarks.track import TrackBenchmark


class TestFingerprintStructure(unittest.TestCase):
    @staticmethod
    def _load_track(source, name, directory):
        path = Path(directory) / (name + ".py")
        path.write_text(source, encoding="utf-8")
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            spec.loader.exec_module(module)
            return module.track_value
        finally:
            del sys.modules[name]

    def test_control_flow_indentation_is_semantic(self):
        outside = (
            "def track_value():\n    if False:\n        return 1\n    return 2\n"
        )
        inside = (
            "def track_value():\n    if False:\n        return 1\n        return 2\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            first = self._load_track(outside, "outside", directory)
            second = self._load_track(inside, "inside", directory)
            self.assertEqual(first(), 2)
            self.assertIsNone(second())
            self.assertNotEqual(code_fingerprint(outside), code_fingerprint(inside))
            first_bench = TrackBenchmark("track_value", first, [first])
            second_bench = TrackBenchmark("track_value", second, [second])
        for benchmark in (first_bench, second_bench):
            self.assertEqual(
                benchmark.version, sha256(benchmark.code.encode()).hexdigest()
            )
            self.assertEqual(
                benchmark.version_alts, (code_fingerprint(benchmark.code),)
            )
        self.assertNotEqual(first_bench.version_alts, second_bench.version_alts)

    def test_logical_line_boundaries_are_semantic(self):
        subtraction = "def track_value():\n    x = 3 - 2\n    return x\n"
        separate = "def track_value():\n    x = 3\n    -2\n    return x\n"
        with tempfile.TemporaryDirectory() as directory:
            first = self._load_track(subtraction, "subtraction", directory)
            second = self._load_track(separate, "separate", directory)
            self.assertEqual(first(), 1)
            self.assertEqual(second(), 3)
        self.assertNotEqual(code_fingerprint(subtraction), code_fingerprint(separate))

    def test_indent_width_and_comment_whitespace_are_cosmetic(self):
        base = "def track_value():\n    if True:\n        return 1 + 2\n"
        variants = (
            "def track_value():\n  if True:\n    return 1+2 # comment\n",
            "def track_value():\n\tif True:\n\t\treturn 1+2\n",
            (
                "def track_value():\n    # comment\n    if True:\n\n"
                "        return 1+2"
            ),
        )
        for variant in variants:
            with self.subTest(variant=variant):
                compile(variant, "<test>", "exec")
                self.assertEqual(code_fingerprint(base), code_fingerprint(variant))

    def test_nonlogical_wrapping_is_cosmetic(self):
        single = "def track_value():\n    return (1 + 2)\n"
        wrapped = (
            "def track_value():\n    return (\n        1 + # comment\n"
            "        2\n    )\n"
        )
        compile(wrapped, "<test>", "exec")
        self.assertEqual(code_fingerprint(single), code_fingerprint(wrapped))

    def test_raw_fallback_for_incomplete_tokens(self):
        incomplete = "def track_value():\n    return (1 +\n"
        self.assertEqual(
            code_fingerprint(incomplete), sha256(incomplete.encode()).hexdigest()
        )

    def test_explicit_benchmark_version_unchanged(self):
        def track_value():
            return 1

        track_value.version = "explicit-user-version"
        benchmark = TrackBenchmark("track_value", track_value, [track_value])
        self.assertEqual(benchmark.version, "explicit-user-version")
        self.assertEqual(benchmark.version_alts, ())


if __name__ == "__main__":
    unittest.main()
