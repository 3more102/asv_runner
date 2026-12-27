"""Raw timing must preserve benchmark source across the child interpreter."""

import math
import unittest

from asv_runner.benchmarks.timeraw import TimerawBenchmark, _SeparateProcessTimer


class TestTimerawSource(unittest.TestCase):
    def run_source(self, source, number=1):
        elapsed = _SeparateProcessTimer(lambda: source).timeit(number)
        self.assertTrue(math.isfinite(elapsed))
        self.assertGreaterEqual(elapsed, 0)

    def test_plain_statement(self):
        self.run_source("assert 1 + 1 == 2", number=3)

    def test_raw_backslash_statement(self):
        self.run_source(r'assert len(r"\n") == 2')

    def test_escaped_string_statement(self):
        self.run_source(r'assert ord("\n") == 10')

    def test_literal_backslash_statement(self):
        self.run_source(r'assert chr(92) == "\\"')

    def test_raw_tab_statement(self):
        self.run_source(r'assert len(r"\t") == 2')

    def test_unicode_escape_statement(self):
        self.run_source(r'assert len(r"\u00e9") == 6')

    def test_null_escape_statement(self):
        self.run_source(r'assert ord("\x00") == 0')

    def test_setup_escaped_value(self):
        self.run_source((r'assert x == chr(10)', r'x = "\n"'))

    def test_setup_raw_value(self):
        self.run_source((r'assert len(x) == 2', r'x = r"\n"'))

    def test_triple_quotes(self):
        self.run_source('assert len("""abc""") == 3')
        self.run_source("assert len('''abc''') == 3")

    def test_non_ascii_source(self):
        self.run_source('assert len("é") == 1')

    def test_dedent_multiline_statement_and_setup(self):
        self.run_source((
            """
            assert value == 2
            assert value + 1 == 3
            """,
            """
            value = 2
            """,
        ))

    def test_public_timeraw_benchmark_run(self):
        def timeraw_escaped():
            return r'assert len(r"\n") == 2'

        timeraw_escaped.number = 2
        timeraw_escaped.repeat = 2
        timeraw_escaped.warmup_time = 0
        timeraw_escaped.min_run_count = 1
        timeraw_escaped.rounds = 1

        benchmark = TimerawBenchmark(
            "m.timeraw_escaped", timeraw_escaped, [timeraw_escaped]
        )
        result = benchmark.run()
        self.assertEqual(result["number"], 2)
        self.assertEqual(len(result["samples"]), 2)
        self.assertTrue(all(math.isfinite(v) and v >= 0 for v in result["samples"]))


if __name__ == "__main__":
    unittest.main()
