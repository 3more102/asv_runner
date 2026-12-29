"""Runner check must reject parameters it can never supply positionally."""

import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class TestRequiredKeywordOnly(unittest.TestCase):
    def check_suite(self, source, valid):
        with tempfile.TemporaryDirectory() as tmp:
            package = pathlib.Path(tmp) / "kwonly_suite"
            package.mkdir()
            (package / "__init__.py").write_text(source, encoding="utf-8")
            env = dict(os.environ, PYTHONPATH=str(ROOT))
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import sys; from asv_runner.check import _check;"
                    "_check(sys.argv[1:])",
                    str(package),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 0 if valid else 1, result.stdout)
        self.assertEqual(result.stderr, "")
        if not valid:
            self.assertIn("required keyword-only", result.stdout)
            self.assertIn("required", result.stdout)

    def test_required_call(self):
        self.check_suite("def track_example(*, required): return required\n", False)

    def test_required_with_positional_and_varargs(self):
        self.check_suite(
            "def track_example(value, *other, required, **kwargs): return value\n"
            "track_example.params = [1, 2]\n",
            False,
        )

    def test_required_bound_method(self):
        self.check_suite(
            "class Example:\n"
            "    def track_example(self, *, required): return required\n",
            False,
        )

    def test_required_setup(self):
        self.check_suite(
            "def setup(*, required): pass\ndef track_example(): return 1\n",
            False,
        )

    def test_required_teardown(self):
        self.check_suite(
            "def teardown(*, required): pass\ndef track_example(): return 1\n",
            False,
        )

    def test_required_setup_cache(self):
        self.check_suite(
            "def setup_cache(*, required): return required\n"
            "def track_example(cache): return cache\n",
            False,
        )

    def test_optional_keyword_only(self):
        self.check_suite("def track_example(*, required=42): return required\n", True)

    def test_optional_bound_and_positional(self):
        self.check_suite(
            "class Example:\n    params = [1, 2]\n"
            "    def track_example(self, value, *, required=42): return value\n",
            True,
        )

    def test_optional_hooks(self):
        self.check_suite(
            "def setup(*, required=1): pass\n"
            "def teardown(*, required=None): pass\n"
            "def track_example(**kwargs): return 1\n",
            True,
        )


if __name__ == "__main__":
    unittest.main()
