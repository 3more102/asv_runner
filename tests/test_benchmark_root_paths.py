import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from asv_runner.check import _check
from asv_runner.discovery import get_benchmark_from_name, list_benchmarks
from asv_runner.run import _run


class BenchmarkRootPaths(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "bench_root_test"
        self.root.mkdir()
        (self.root / "__init__.py").write_text("")
        (self.root / "sample.py").write_text(
            "def track_result():\n    return 17\n"
            "class Sample:\n    def track_value(self):\n        return 23\n"
        )
        self.old_path = sys.meta_path[:]
        self.old_cwd = os.getcwd()

    def tearDown(self):
        os.chdir(self.old_cwd)
        sys.meta_path[:] = self.old_path
        for key in list(sys.modules):
            if key == self.root.name or key.startswith(self.root.name + "."):
                del sys.modules[key]
        self.temp.cleanup()

    def test_discovery_root_spellings(self):
        expected = ["sample.Sample.track_value", "sample.track_result"]
        os.chdir(self.root)
        for spelling in (str(self.root), str(self.root) + os.sep, ".", "./"):
            with self.subTest(spelling=spelling):
                fp = io.StringIO()
                list_benchmarks(spelling, fp)
                self.assertEqual(
                    sorted(x["name"] for x in json.loads(fp.getvalue())), expected
                )

    def test_lookup_and_run(self):
        os.chdir(self.root)
        for spelling in (str(self.root), str(self.root) + os.sep, ".", "./"):
            with self.subTest(spelling=spelling):
                for name, result in (
                    ("sample.track_result", 17),
                    ("sample.Sample.track_value", 23),
                ):
                    self.assertEqual(get_benchmark_from_name(spelling, name).name, name)
                    output = Path(self.temp.name) / "result.json"
                    _run((spelling, name, "{}", "None", str(output)))
                    self.assertEqual(json.loads(output.read_text()), result)

    def test_parent_traversal_through_symlink(self):
        # Lexically normalizing link/../bench could select a different suite.
        destination = self.root.parent / "actual"
        target = destination / "nested"
        target.mkdir(parents=True)
        link = self.root.parent / "link"
        try:
            link.symlink_to(target, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("directory symlinks unavailable")
        suite = destination / self.root.name
        suite.mkdir()
        (suite / "__init__.py").write_text("def track_top():\n    return 99\n")
        fp = io.StringIO()
        list_benchmarks(str(link / ".." / self.root.name) + os.sep, fp)
        self.assertEqual([x["name"] for x in json.loads(fp.getvalue())], ["track_top"])
        self.assertEqual(
            get_benchmark_from_name(
                str(link / ".." / self.root.name), "track_top"
            ).do_run(),
            99,
        )

    def test_check_root_spellings(self):
        os.chdir(self.root)
        for spelling in (str(self.root), str(self.root) + os.sep, ".", "./"):
            with self.subTest(spelling=spelling):
                with self.assertRaises(SystemExit) as exc:
                    _check((spelling,))
                self.assertEqual(exc.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
