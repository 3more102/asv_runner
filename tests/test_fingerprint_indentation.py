import ast
import unittest

from asv_runner.benchmarks._base import code_fingerprint


class TestFingerprintIndentation(unittest.TestCase):
    def test_scope_changes_fingerprint(self):
        examples = [
            (
                "def f(x):\n    if x:\n        x += 1\n    return x\n",
                "def f(x):\n    if x:\n        x += 1\n        return x\n",
            ),
            (
                "def f(x):\n    for i in x:\n        a = i + 1\n    b = a\n",
                "def f(x):\n    for i in x:\n        a = i + 1\n        b = a\n",
            ),
            (
                "def f(x):\n    if x:\n        if x > 1:\n"
                "            x += 1\n        x *= 2\n",
                "def f(x):\n    if x:\n        if x > 1:\n"
                "            x += 1\n    x *= 2\n",
            ),
        ]
        for a, b in examples:
            with self.subTest(a=a, b=b):
                self.assertNotEqual(ast.dump(ast.parse(a)), ast.dump(ast.parse(b)))
                self.assertNotEqual(code_fingerprint(a), code_fingerprint(b))

    def test_indentation_width_and_comments_still_ignored(self):
        a = "def f(x):\n    if x:\n        x += 1\n    return x\n"
        for b in [
            "def f(x):\n  if x:\n    x += 1\n  return x\n",
            "def f(x):\n\tif x:\n\t\tx+=1\n\treturn x\n",
            "def f(x):\n    if x: # comment\n        x+=1\n\n    return x\n",
        ]:
            with self.subTest(b=b):
                self.assertEqual(ast.dump(ast.parse(a)), ast.dump(ast.parse(b)))
                self.assertEqual(code_fingerprint(a), code_fingerprint(b))
