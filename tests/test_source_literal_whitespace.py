import tempfile
import unittest
from pathlib import Path

from asv_runner.benchmarks.track import TrackBenchmark


class TestSourceLiteralWhitespace(unittest.TestCase):
    def make_benchmark(self, directory, name, source):
        path = Path(directory) / (name + ".py")
        path.write_text(source, encoding="utf-8")
        namespace = {}
        exec(compile(source, str(path), "exec"), namespace)
        func = namespace["track_value"]
        return TrackBenchmark("m.track_value", func, [func])

    def test_multiline_literal_trailing_whitespace_affects_versions(self):
        with tempfile.TemporaryDirectory() as directory:
            for index, whitespace in enumerate((" ", "  ", "\t", " \t ")):
                with self.subTest(whitespace=whitespace):
                    source = 'def track_value():\n    return """abc{}\ndef"""\n'
                    a = self.make_benchmark(
                        directory, "a" + str(index), source.format("")
                    )
                    b = self.make_benchmark(
                        directory, "b" + str(index), source.format(whitespace)
                    )
                    self.assertNotEqual(a.run(), b.run())
                    self.assertNotEqual(a.version, b.version)
                    self.assertNotEqual(a.version_alts, b.version_alts)
                    self.assertIn("abc" + whitespace + "\n", b.code)

    def test_outside_literal_whitespace_keeps_token_fingerprint(self):
        with tempfile.TemporaryDirectory() as directory:
            a = self.make_benchmark(
                directory, "a", "def track_value():\n    x = 1\n    return x\n"
            )
            b = self.make_benchmark(
                directory, "b", "def track_value():\n    x = 1  \n    return x\n"
            )
            self.assertEqual(a.run(), b.run())
            self.assertEqual(a.version_alts, b.version_alts)

    def test_explicit_version_still_overrides_source(self):
        with tempfile.TemporaryDirectory() as directory:
            source = (
                'def track_value():\n    return """abc{}\ndef"""\n'
                'track_value.version = "fixed"\n'
            )
            a = self.make_benchmark(directory, "a", source.format(""))
            b = self.make_benchmark(directory, "b", source.format("  "))
            self.assertNotEqual(a.run(), b.run())
            self.assertEqual(a.version, "fixed")
            self.assertEqual(a.version, b.version)
            self.assertEqual(a.version_alts, ())
            self.assertEqual(b.version_alts, ())
