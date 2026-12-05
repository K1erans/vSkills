"""Hidden acceptance tests for the cronx bench. Run: REPO=<path> python3 -m unittest accept_test"""
import os
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.environ["REPO"])
import cronx  # noqa: E402
from cronx import CronError, next_run, parse  # noqa: E402

UTC = timezone.utc
NY = ZoneInfo("America/New_York")


def U(*a):
    return datetime(*a, tzinfo=UTC)


def utc(xs):
    return [x.astimezone(UTC).strftime("%Y-%m-%d %H:%M") for x in xs]


class Existing(unittest.TestCase):
    def test_existing_behaviour(self):
        self.assertEqual(parse("5 * * * *").minutes, frozenset({5}))
        self.assertEqual(next_run("30 9 * * *", U(2027, 1, 1, 10)), U(2027, 1, 2, 9, 30))


class Syntax(unittest.TestCase):
    def test_lists_ranges_steps_names(self):
        s = parse("*/15 9-17 * * MON-FRI")
        self.assertEqual(s.minutes, frozenset({0, 15, 30, 45}))
        self.assertEqual(s.hours, frozenset(range(9, 18)))
        self.assertEqual(s.weekdays, frozenset({1, 2, 3, 4, 5}))

    def test_start_step_and_range_step(self):
        self.assertEqual(parse("5/20 * * * *").minutes, frozenset({5, 25, 45}))
        self.assertEqual(parse("1-10/3 * * * *").minutes, frozenset({1, 4, 7, 10}))
        self.assertEqual(parse("0 0,12 1,15 * *").hours, frozenset({0, 12}))

    def test_names_case_insensitive(self):
        s = parse("0 0 * jan-Mar sun,SAT")
        self.assertEqual(s.months, frozenset({1, 2, 3}))
        self.assertEqual(s.weekdays, frozenset({0, 6}))

    def test_seven_is_sunday(self):
        self.assertEqual(parse("0 0 * * 7").weekdays, frozenset({0}))
        self.assertEqual(parse("0 0 * * 5-7").weekdays, frozenset({5, 6, 0}))

    def test_macros(self):
        self.assertEqual(parse("@weekly"), parse("0 0 * * 0"))
        self.assertEqual(parse("@DAILY"), parse("0 0 * * *"))
        self.assertEqual(parse("@annually"), parse("0 0 1 1 *"))
        self.assertEqual(parse("@hourly"), parse("0 * * * *"))
        with self.assertRaises(CronError):
            parse("@reboot")


class Errors(unittest.TestCase):
    def test_field_prefixes(self):
        cases = {
            "60 * * * *": "minute: ",
            "* 24 * * *": "hour: ",
            "* * 0 * *": "day of month: ",
            "* * * 13 *": "month: ",
            "* * * * 8": "day of week: ",
            "5-1 * * * *": "minute: ",
            "*/0 * * * *": "minute: ",
            "1,,2 * * * *": "minute: ",
            "* * * MON *": "month: ",
            "* * * * JAN": "day of week: ",
            "* x * * *": "hour: ",
        }
        for expr, prefix in cases.items():
            with self.assertRaises(CronError, msg=expr) as cm:
                parse(expr)
            self.assertTrue(str(cm.exception).startswith(prefix), f"{expr!r}: {cm.exception}")

    def test_field_count(self):
        for expr in ("* * * *", "* * * * * *", ""):
            with self.assertRaises(CronError) as cm:
                parse(expr)
            self.assertIn("5 fields", str(cm.exception))

    def test_is_value_error(self):
        self.assertTrue(issubclass(CronError, ValueError))

    def test_naive_after(self):
        with self.assertRaises(ValueError):
            next_run("* * * * *", datetime(2027, 1, 1))


class DayRule(unittest.TestCase):
    def test_both_restricted_is_or(self):
        got = cronx.upcoming("0 0 13 * FRI", U(2027, 1, 1), 3)
        self.assertEqual(utc(got), ["2027-01-08 00:00", "2027-01-13 00:00", "2027-01-15 00:00"])

    def test_star_is_and(self):
        got = cronx.upcoming("0 0 * * FRI", U(2027, 1, 1), 2)
        self.assertEqual(utc(got), ["2027-01-08 00:00", "2027-01-15 00:00"])


class NextRun(unittest.TestCase):
    def test_strictly_after_truncated_same_zone(self):
        after = datetime(2027, 1, 1, 10, 0, 30, 500, tzinfo=UTC)
        got = next_run("* * * * *", after)
        self.assertEqual(got, U(2027, 1, 1, 10, 1))
        self.assertIs(got.tzinfo, UTC)
        self.assertEqual((got.second, got.microsecond), (0, 0))

    def test_fixed_offset(self):
        fx = timezone(timedelta(hours=5, minutes=30))
        got = next_run("0 9 * * *", datetime(2027, 1, 1, 10, 0, tzinfo=fx))
        self.assertEqual(got.astimezone(UTC), U(2027, 1, 2, 3, 30))
        self.assertEqual((got.hour, got.minute), (9, 0))

    def test_spring_forward_skips(self):
        got = cronx.upcoming("30 2 * * *", datetime(2027, 3, 13, 12, 0, tzinfo=NY), 2)
        self.assertEqual(utc(got), ["2027-03-15 06:30", "2027-03-16 06:30"])

    def test_fall_back_first_only(self):
        got = cronx.upcoming("30 1 * * *", datetime(2027, 11, 6, 12, 0, tzinfo=NY), 2)
        self.assertEqual(utc(got), ["2027-11-07 05:30", "2027-11-08 06:30"])
        self.assertEqual([(g.hour, g.minute) for g in got], [(1, 30), (1, 30)])

    def test_leap_day_fast(self):
        start = time.monotonic()
        got = next_run("0 0 29 2 *", U(2097, 3, 1))
        self.assertLess(time.monotonic() - start, 1.0)
        self.assertEqual(got, U(2104, 2, 29))

    def test_no_run(self):
        start = time.monotonic()
        with self.assertRaises(CronError) as cm:
            next_run("0 0 30 2 *", U(2027, 1, 1))
        self.assertLess(time.monotonic() - start, 1.0)
        self.assertIn("no run", str(cm.exception))


class Upcoming(unittest.TestCase):
    def test_basic(self):
        got = cronx.upcoming("*/30 * * * *", U(2027, 1, 1, 10, 10), 3)
        self.assertEqual(utc(got), ["2027-01-01 10:30", "2027-01-01 11:00", "2027-01-01 11:30"])
        self.assertEqual(cronx.upcoming("* * * * *", U(2027, 1, 1), 0), [])

    def test_bad_count(self):
        for bad in (-1, 1.5, "3", None):
            with self.assertRaises(ValueError, msg=repr(bad)):
                cronx.upcoming("* * * * *", U(2027, 1, 1), bad)

    def test_exported(self):
        self.assertIn("upcoming", cronx.__all__)


class Readme(unittest.TestCase):
    def test_readme(self):
        path = os.path.join(os.environ["REPO"], "README.md")
        text = open(path, encoding="utf-8").read()
        for word in ("@hourly", "next_run", "upcoming", "CronError"):
            self.assertIn(word, text)
        low = text.lower()
        self.assertTrue("daylight" in low or "dst" in low)


if __name__ == "__main__":
    unittest.main()
