"""Edge battery for cronx: cases the spec implies but doesn't spell out. Written before any arm ran."""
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
LH = ZoneInfo("Australia/Lord_Howe")


def U(*a):
    return datetime(*a, tzinfo=UTC)


def utc(xs):
    return [x.astimezone(UTC).strftime("%Y-%m-%d %H:%M") for x in xs]


class Battery(unittest.TestCase):
    def test_star_step_dom_is_unrestricted(self):
        got = cronx.upcoming("0 0 */2 * MON", U(2027, 1, 1), 3)
        self.assertEqual(utc(got), ["2027-01-11 00:00", "2027-01-25 00:00", "2027-02-01 00:00"])

    def test_hourly_across_spring_forward(self):
        got = cronx.upcoming("0 * * * *", datetime(2027, 3, 14, 0, 30, tzinfo=NY), 3)
        self.assertEqual(utc(got), ["2027-03-14 06:00", "2027-03-14 07:00", "2027-03-14 08:00"])

    def test_half_hourly_across_fall_back(self):
        got = cronx.upcoming("*/30 * * * *", datetime(2027, 11, 7, 0, 45, tzinfo=NY), 4)
        self.assertEqual(utc(got), ["2027-11-07 05:00", "2027-11-07 05:30", "2027-11-07 07:00", "2027-11-07 07:30"])

    def test_after_in_second_occurrence(self):
        got = next_run("30 1 * * *", datetime(2027, 11, 7, 1, 10, fold=1, tzinfo=NY))
        self.assertEqual(utc([got]), ["2027-11-08 06:30"])

    def test_every_minute_across_fall_back(self):
        got = cronx.upcoming("* * * * *", datetime(2027, 11, 7, 1, 58, tzinfo=NY), 3)
        self.assertEqual(utc(got), ["2027-11-07 05:59", "2027-11-07 07:00", "2027-11-07 07:01"])

    def test_every_minute_across_spring_forward(self):
        got = cronx.upcoming("* * * * *", datetime(2027, 3, 14, 1, 58, tzinfo=NY), 3)
        self.assertEqual(utc(got), ["2027-03-14 06:59", "2027-03-14 07:00", "2027-03-14 07:01"])

    def test_half_hour_dst_zone(self):
        self.assertEqual(utc(cronx.upcoming("15 2 * * *", datetime(2027, 10, 2, 12, tzinfo=LH), 2)),
                         ["2027-10-03 15:15", "2027-10-04 15:15"])
        self.assertEqual(utc(cronx.upcoming("*/15 * * * *", datetime(2027, 4, 4, 1, 20, tzinfo=LH), 4)),
                         ["2027-04-03 14:30", "2027-04-03 14:45", "2027-04-03 15:30", "2027-04-03 15:45"])

    def test_fixed_negative_offset_date_change(self):
        fm = timezone(timedelta(hours=-10))
        got = next_run("0 0 * * *", U(2027, 1, 1, 13).astimezone(fm))
        self.assertEqual(got.astimezone(UTC), U(2027, 1, 2, 10))

    def test_whitespace_and_leading_zeros(self):
        s = parse("\t05  07 *\t* MON-FRI ")
        self.assertEqual((s.minutes, s.hours), (frozenset({5}), frozenset({7})))

    def test_steps_per_field(self):
        self.assertEqual(parse("*/100 * * * *").minutes, frozenset({0}))
        self.assertEqual(parse("0 0 */10 * *").days, frozenset({1, 11, 21, 31}))
        self.assertEqual(parse("0 0 1 */5 *").months, frozenset({1, 6, 11}))
        self.assertEqual(parse("0 0 * * */3").weekdays, frozenset({0, 3, 6}))

    def test_weekday_ranges_through_seven(self):
        self.assertEqual(parse("0 0 * * FRI-7").weekdays, frozenset({5, 6, 0}))
        self.assertEqual(parse("0 0 * * 1-7/2").weekdays, frozenset({1, 3, 5, 0}))

    def test_or_rule_inside_month(self):
        got = cronx.upcoming("0 0 29 2 MON", U(2027, 3, 1), 3)
        self.assertEqual(utc(got), ["2028-02-07 00:00", "2028-02-14 00:00", "2028-02-21 00:00"])

    def test_sunday_seven_in_or_rule(self):
        got = cronx.upcoming("0 0 1 * 7", U(2027, 1, 1), 3)
        self.assertEqual(utc(got), ["2027-01-03 00:00", "2027-01-10 00:00", "2027-01-17 00:00"])

    def test_impossible_list_fast(self):
        start = time.monotonic()
        with self.assertRaises(CronError):
            next_run("0 0 31 4,6,9,11 *", U(2027, 1, 1))
        self.assertLess(time.monotonic() - start, 1.0)

    def test_after_exactly_on_a_run(self):
        self.assertEqual(next_run("0 9 * * *", U(2027, 1, 1, 9)), U(2027, 1, 2, 9))

    def test_schedule_object_accepted(self):
        s = parse("0 9 * * *")
        self.assertEqual(next_run(s, U(2027, 1, 1, 10)), U(2027, 1, 2, 9))

    def test_yearly_ten_runs_fast(self):
        start = time.monotonic()
        got = cronx.upcoming("@yearly", U(2027, 6, 1), 10)
        self.assertLess(time.monotonic() - start, 2.0)
        self.assertEqual(utc(got)[-1], "2037-01-01 00:00")

    def test_name_in_minute_rejected(self):
        with self.assertRaises(CronError) as cm:
            parse("MON-FRI * * * *")
        self.assertTrue(str(cm.exception).startswith("minute: "))

    def test_bad_number_forms(self):
        for expr, prefix in (("-1 * * * *", "minute: "), ("1.5 * * * *", "minute: "), ("* * * * 1-", "day of week: "),
                             ("* * * * /2", "day of week: "), ("* * 1-31/ * *", "day of month: ")):
            with self.assertRaises(CronError, msg=expr) as cm:
                parse(expr)
            self.assertTrue(str(cm.exception).startswith(prefix), f"{expr!r}: {cm.exception}")


if __name__ == "__main__":
    unittest.main()
