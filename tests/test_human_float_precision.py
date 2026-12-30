import unittest

from asv_runner.util import human_float


class TestHumanFloatPrecision(unittest.TestCase):
    def test_scientific_significant_digits(self):
        for value, digits, expected in [
            (1.234567e-8, 1, "1e-08"),
            (1.234567e-8, 3, "1.23e-08"),
            (-1.234567e-8, 4, "-1.235e-08"),
            (1.234567e10, 3, "1.23e+10"),
            (-1.234567e10, 5, "-1.2346e+10"),
        ]:
            with self.subTest(value=value, digits=digits):
                self.assertEqual(human_float(value, digits), expected)

    def test_sign_does_not_consume_padding(self):
        for value, digits, expected in [
            (-1, 3, "-1.00"),
            (-12, 3, "-12.0"),
            (-123, 5, "-123.00"),
            (1, 3, "1.00"),
            (12, 3, "12.0"),
            (123, 5, "123.00"),
        ]:
            with self.subTest(value=value, digits=digits):
                self.assertEqual(
                    human_float(value, digits, significant_zeros=True), expected
                )

    def test_ordinary_decimal_formatting(self):
        self.assertEqual(human_float(1.234), "1.23")
        self.assertEqual(human_float(-1.2), "-1.2")
        self.assertEqual(human_float(-1.2, significant_zeros=True), "-1.20")
        self.assertEqual(human_float(0.0), "0")
        self.assertEqual(human_float(float("inf")), "inf")
        self.assertEqual(human_float(float("nan")), "nan")
