import unittest

from asv_runner.util import human_time


class TestHumanTime(unittest.TestCase):
    def test_largest_unit(self):
        century = 60 * 60 * 24 * 7 * 52 * 100
        self.assertEqual(human_time(century), "1.00C")
        self.assertEqual(human_time(2 * century), "2.00C")
        self.assertEqual(human_time(2 * century, century / 10), "2.00±0.1C")

    def test_year_unit(self):
        year = 60 * 60 * 24 * 7 * 52
        self.assertEqual(human_time(2 * year), "2.00y")
        self.assertEqual(human_time(0), "0s")
        self.assertEqual(human_time(float("nan")), "n/a")
