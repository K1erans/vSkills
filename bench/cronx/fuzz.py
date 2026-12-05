"""Differential fuzz: random valid expressions and start times vs the brute-force oracle.
Usage: REPO=<path> [FUZZ_GAPS=1] python3 fuzz.py [cases]   (FUZZ_GAPS keeps start times inside a spring-forward gap, read as their real instant)   prints mismatch counts; deterministic seed."""
import os
import random
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oracle  # noqa: E402

sys.path.insert(0, os.environ["REPO"])
import cronx  # noqa: E402

UTC = timezone.utc
ZONES = [UTC, ZoneInfo("America/New_York"), ZoneInfo("Australia/Lord_Howe"), ZoneInfo("Europe/London"),
         timezone(timedelta(hours=5, minutes=45))]
STARTS = [datetime(2027, 3, 13, 22), datetime(2027, 11, 6, 22), datetime(2027, 10, 2, 22), datetime(2027, 4, 3, 22),
          datetime(2027, 3, 27, 22), datetime(2027, 10, 30, 22), datetime(2028, 2, 27), datetime(2027, 12, 31, 20)]
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
DOW = "SUN MON TUE WED THU FRI SAT".split()


def item(r, lo, hi, names=None):
    k = r.random()
    if k < 0.25:
        return "*" if r.random() < 0.6 else f"*/{r.randint(1, max(1, (hi - lo) // 2))}"
    a = r.randint(lo, hi)
    fmt = (lambda v: names[v - lo] if names and r.random() < 0.4 and v - lo < len(names) else str(v))
    if k < 0.55:
        return fmt(a)
    b = r.randint(a, hi)
    s = f"{fmt(a)}-{fmt(b)}"
    return s + (f"/{r.randint(1, 4)}" if r.random() < 0.3 else "")


def field(r, lo, hi, names=None, star_bias=0.0):
    if r.random() < star_bias:
        return "*"
    return ",".join(item(r, lo, hi, names) for _ in range(r.choice([1, 1, 1, 2, 3])))


def expr(r):
    return " ".join([field(r, 0, 59), field(r, 0, 23, star_bias=0.3), field(r, 1, 31, star_bias=0.6),
                     field(r, 1, 12, MON, star_bias=0.7), field(r, 0, 6, DOW, star_bias=0.6)])


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    r = random.Random(20261205)
    checked = mism = errs = 0
    examples = []
    while checked < n:
        e = expr(r)
        tz = r.choice(ZONES)
        start = r.choice(STARTS) + timedelta(minutes=r.randint(0, 6 * 60), seconds=r.choice([0, 0, 30]))
        fold = r.choice([0, 1])
        after = start.replace(tzinfo=tz, fold=fold) if isinstance(tz, ZoneInfo) else start.replace(tzinfo=tz)
        if not os.environ.get("FUZZ_GAPS") and after.astimezone(UTC).astimezone(tz).replace(tzinfo=None, fold=0) != after.replace(tzinfo=None, fold=0):
            continue  # a wall time inside a spring-forward gap: the spec doesn't define it
        want = oracle.next_run(e, after, limit_days=45)
        if want is None:
            continue
        checked += 1
        try:
            got = cronx.next_run(e, after)
        except Exception as ex:  # noqa: BLE001
            errs += 1
            if len(examples) < 8:
                examples.append(f"ERR  {e!r} after {after.isoformat()} fold={fold}: {type(ex).__name__}: {ex}")
            continue
        if got.astimezone(UTC) != want.astimezone(UTC):
            mism += 1
            if len(examples) < 8:
                examples.append(f"DIFF {e!r} after {after.isoformat()} fold={fold}: got {got.astimezone(UTC)} want {want.astimezone(UTC)}")
    for x in examples:
        print(x)
    print(f"fuzz: {checked - mism - errs} ok, {mism} wrong, {errs} errors")


if __name__ == "__main__":
    main()
