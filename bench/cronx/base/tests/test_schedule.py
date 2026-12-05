import unittest
from datetime import datetime, timezone

from cronx import CronError, next_run, parse

UTC = timezone.utc


class ParseTest(unittest.TestCase):
    def test_star_and_numbers(self):
        s = parse("5 * * * *")
        self.assertEqual(s.minutes, frozenset({5}))
        self.assertEqual(len(s.hours), 24)

    def test_wrong_field_count(self):
        with self.assertRaises(CronError):
            parse("* * * *")

    def test_out_of_range(self):
        with self.assertRaises(CronError):
            parse("60 * * * *")


class NextRunTest(unittest.TestCase):
    def test_every_minute(self):
        after = datetime(2027, 1, 1, 10, 0, 30, tzinfo=UTC)
        self.assertEqual(next_run("* * * * *", after), datetime(2027, 1, 1, 10, 1, tzinfo=UTC))

    def test_daily(self):
        after = datetime(2027, 1, 1, 10, 0, tzinfo=UTC)
        self.assertEqual(next_run("30 9 * * *", after), datetime(2027, 1, 2, 9, 30, tzinfo=UTC))


if __name__ == "__main__":
    unittest.main()
