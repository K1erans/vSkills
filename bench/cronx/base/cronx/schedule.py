"""Cron expressions: five fields, each `*` or a single number."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

FIELDS = [
    ("minute", 0, 59),
    ("hour", 0, 23),
    ("day of month", 1, 31),
    ("month", 1, 12),
    ("day of week", 0, 6),
]


class CronError(ValueError):
    """Raised for an expression that can't be parsed."""


@dataclass(frozen=True)
class Schedule:
    """The set of allowed values for each of the five fields."""

    minutes: frozenset[int]
    hours: frozenset[int]
    days: frozenset[int]
    months: frozenset[int]
    weekdays: frozenset[int]

    def matches(self, dt: datetime) -> bool:
        """True if dt's wall-clock minute is in the schedule."""
        return (
            dt.minute in self.minutes
            and dt.hour in self.hours
            and dt.day in self.days
            and dt.month in self.months
            and (dt.weekday() + 1) % 7 in self.weekdays
        )


def _field(text: str, name: str, lo: int, hi: int) -> frozenset[int]:
    if text == "*":
        return frozenset(range(lo, hi + 1))
    if not text.isdigit():
        raise CronError(f"{name}: bad value {text!r}")
    value = int(text)
    if not lo <= value <= hi:
        raise CronError(f"{name}: {value} out of range {lo}-{hi}")
    return frozenset([value])


def parse(expr: str) -> Schedule:
    """Parse a five-field cron expression."""
    parts = expr.split()
    if len(parts) != 5:
        raise CronError(f"expected 5 fields, got {len(parts)}")
    sets = [_field(p, name, lo, hi) for p, (name, lo, hi) in zip(parts, FIELDS)]
    return Schedule(*sets)


def next_run(expr: str | Schedule, after: datetime) -> datetime:
    """The first minute strictly after `after` that the schedule matches."""
    sched = parse(expr) if isinstance(expr, str) else expr
    t = after.replace(second=0, microsecond=0) + timedelta(minutes=1)
    for _ in range(366 * 24 * 60):
        if sched.matches(t):
            return t
        t += timedelta(minutes=1)
    raise CronError("no run within a year")
