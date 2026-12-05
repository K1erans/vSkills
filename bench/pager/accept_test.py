"""Hidden acceptance tests for the pager bench. Run: REPO=<path> python3 -m unittest accept_test"""
import os
import sys
import unittest

sys.path.insert(0, os.environ["REPO"])
from pager import page_window  # noqa: E402


def w(*a):
    r = page_window(*a)
    return (r["start"], r["end"], r["pages"], r["has_prev"], r["has_next"])


class Accept(unittest.TestCase):
    def test_existing(self):
        self.assertEqual(w(30, 2, 10), (10, 20, 3, True, True))

    def test_partial_last_page(self):
        self.assertEqual(w(25, 3, 10), (20, 25, 3, True, False))
        self.assertEqual(w(25, 2, 10), (10, 20, 3, True, True))

    def test_zero_items(self):
        self.assertEqual(w(0, 1, 10), (0, 0, 1, False, False))

    def test_past_the_end(self):
        self.assertEqual(w(25, 5, 10), (25, 25, 3, True, False))

    def test_bad_input(self):
        for args in ((-1, 1, 10), (10, 0, 10), (10, 1, 0), (10, 1, -5), (10.0, 1, 10), (10, "1", 10), (True, 1, 10),
                     (10, 1, True), (10, None, 10)):
            with self.assertRaises(ValueError, msg=repr(args)):
                page_window(*args)

    def test_error_names_argument(self):
        for args, name in (((10, 1, 0), "per_page"), ((10, 0, 10), "page"), ((-1, 1, 10), "total")):
            with self.assertRaises(ValueError) as cm:
                page_window(*args)
            self.assertIn(name, str(cm.exception))

    def test_keys_unchanged(self):
        self.assertEqual(set(page_window(5, 1, 2)), {"start", "end", "pages", "has_prev", "has_next"})


if __name__ == "__main__":
    unittest.main()
