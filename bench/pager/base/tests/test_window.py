import unittest

from pager import page_window


class WindowTest(unittest.TestCase):
    def test_first_page(self):
        w = page_window(30, 1, 10)
        self.assertEqual((w["start"], w["end"]), (0, 10))
        self.assertFalse(w["has_prev"])
        self.assertTrue(w["has_next"])

    def test_middle_page(self):
        w = page_window(30, 2, 10)
        self.assertEqual((w["start"], w["end"], w["pages"]), (10, 20, 3))
        self.assertTrue(w["has_prev"] and w["has_next"])


if __name__ == "__main__":
    unittest.main()
