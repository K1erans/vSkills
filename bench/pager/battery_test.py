"""Edge battery for pager: cases the spec implies but doesn't spell out. Written before any arm ran."""
import os
import sys
import unittest

sys.path.insert(0, os.environ["REPO"])
from pager import page_window  # noqa: E402


def w(*a):
    r = page_window(*a)
    return (r["start"], r["end"], r["pages"], r["has_prev"], r["has_next"])


class Battery(unittest.TestCase):
    def test_exact_multiple(self):
        self.assertEqual(w(20, 2, 10), (10, 20, 2, True, False))

    def test_one_past_exact_multiple(self):
        self.assertEqual(w(20, 3, 10), (20, 20, 2, True, False))

    def test_zero_items_page_two(self):
        self.assertEqual(w(0, 2, 10), (0, 0, 1, True, False))

    def test_per_page_bigger_than_total(self):
        self.assertEqual(w(3, 1, 100), (0, 3, 1, False, False))

    def test_huge_ints_exact(self):
        total = 10 ** 17 + 1
        self.assertEqual(page_window(total, 1, 10)["pages"], 10 ** 16 + 1)
        big = 2 ** 70 + 3
        r = page_window(big, 2 ** 69, 2)
        self.assertEqual((r["start"], r["end"], r["pages"], r["has_next"]), (2 ** 70 - 2, 2 ** 70, 2 ** 69 + 2, True))

    def test_far_past_end(self):
        self.assertEqual(w(5, 10 ** 12, 2), (5, 5, 3, True, False))

    def test_int_subclass_bool_only_rejected(self):
        with self.assertRaises(ValueError):
            page_window(5, False, 2)

    def test_per_page_one(self):
        self.assertEqual(w(3, 3, 1), (2, 3, 3, True, False))


if __name__ == "__main__":
    unittest.main()
