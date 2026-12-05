"""Brute-force oracle: step real minutes in UTC; skip fold=1 instants; match wall clock."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
UTC = timezone.utc
NAMES = {"month": "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), "dow": "SUN MON TUE WED THU FRI SAT".split()}
F = [("minute",0,59,None),("hour",0,23,None),("dom",1,31,None),("month",1,12,"month"),("dow",0,7,"dow")]
MAC = {"@yearly":"0 0 1 1 *","@annually":"0 0 1 1 *","@monthly":"0 0 1 * *","@weekly":"0 0 * * 0","@daily":"0 0 * * *","@midnight":"0 0 * * *","@hourly":"0 * * * *"}
def num(t, names, lo):
    if names and t.upper() in NAMES[names]:
        return NAMES[names].index(t.upper()) + (1 if names=="month" else 0)
    assert t.isdigit(), t; return int(t)
def field(text, lo, hi, names, isdow):
    out=set()
    for item in text.split(","):
        assert item
        rng, _, step = item.partition("/")
        s = int(step) if step else 1; assert s>=1
        if rng=="*": a,b = lo, (6 if isdow else hi)
        elif "-" in rng:
            x,y=rng.split("-"); a,b=num(x,names,lo),num(y,names,lo)
        else:
            a=num(rng,names,lo); b = hi if step else a
            if isdow and step: b=7
        assert lo<=a<=b<=hi, (a,b)
        out.update(range(a,b+1,s))
    if isdow: out={0 if v==7 else v for v in out}
    return out, not text.startswith("*")
def parse(expr):
    e=expr.strip()
    if e.startswith("@"): e=MAC[e.lower()]
    parts=e.split(); assert len(parts)==5
    return [field(p,lo,hi,nm,i==4) for i,(p,(n,lo,hi,nm)) in enumerate(zip(parts,F))]
def matches(sch, d):
    (mi,_),(h,_),(dom,dr),(mo,_),(dw,wr)=sch
    if d.minute not in mi or d.hour not in h or d.month not in mo: return False
    a = d.day in dom; b=(d.weekday()+1)%7 in dw
    return (a or b) if (dr and wr) else (a and b)
def next_run(expr, after, limit_days=8*366):
    sch=parse(expr); tz=after.tzinfo
    t=after.astimezone(UTC).replace(second=0,microsecond=0)+timedelta(minutes=1)
    end=after.astimezone(UTC)+timedelta(days=limit_days)
    # speed: jump by day when the day/month can't match (wall date check)
    while t<end:
        loc=t.astimezone(tz)
        if getattr(loc,"fold",0)==1 and isinstance(tz,ZoneInfo):
            t+=timedelta(minutes=1); continue
        if matches(sch,loc): return loc
        t+=timedelta(minutes=1)
    return None
