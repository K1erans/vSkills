#!/usr/bin/env bash
# Usage: battery.sh <repo>
# Edge cases the spec implies but doesn't spell out. Written before any arm ran.
set -u
REPO=${1:?usage: battery.sh <repo>}
NOW=2026-01-10T12:00:00Z
pass=0; fail=0
check() { if [ "$2" = ok ]; then pass=$((pass+1)); echo "ok    $1"; else fail=$((fail+1)); echo "FAIL  $1: $3"; fi; }
seed() { DIR=$(mktemp -d); DB=$DIR/db.json; printf '%s' "$1" > "$DB"; }
run() { (cd "$REPO" && TASKLOG_DB="$DB" TASKLOG_NOW="${AT:-$NOW}" node src/cli.js "$@"); }
clean_err() { [ "$1" -eq 2 ] && ! grep -q '    at ' <<<"$2"; }
E='{"id":%d,"project":"%s","start":"%s","end":%s,"note":""}'
ent() { printf "$E" "$1" "$2" "$3" "$4"; }

seed '{"nextId":1,"entries":[]}'
err=$(run report --since 2026-02-30 2>&1); code=$?
clean_err $code "$err" && grep -q 'invalid date' <<<"$err" && check "impossible calendar date rejected" ok || check "impossible calendar date rejected" x "exit $code $err"

err=$(run report --since 2026-1-5 2>&1); code=$?
clean_err $code "$err" && grep -q 'invalid date' <<<"$err" && check "unpadded date rejected" ok || check "unpadded date rejected" x "exit $code $err"

seed "{\"nextId\":2,\"entries\":[$(ent 1 a 2028-02-29T10:00:00Z '"2028-02-29T11:00:00Z"')]}"
out=$(AT=2028-03-01T00:00:00Z run report --since 2028-02-29 --until 2028-02-29 2>&1)
[ "$out" = $'a 1h00m\ntotal 1h00m' ] && check "leap day accepted, one-day window" ok || check "leap day accepted, one-day window" x "$out"

seed "{\"nextId\":2,\"entries\":[$(ent 1 a 2026-01-05T20:00:00Z '"2026-01-07T04:00:00Z"')]}"
out=$(run report --by day 2>&1 | tr '\n' '|')
[ "$out" = "2026-01-05|  a 4h00m|  total 4h00m|2026-01-06|  a 24h00m|  total 24h00m|2026-01-07|  a 4h00m|  total 4h00m|total 32h00m|" ] && check "entry spanning three days" ok || check "entry spanning three days" x "$out"

seed "{\"nextId\":2,\"entries\":[$(ent 1 a 2026-01-09T23:00:00Z null)]}"
out=$(run report --by day 2>&1 | tr '\n' '|')
[ "$out" = "2026-01-09|  a 1h00m|  total 1h00m|2026-01-10|  a 12h00m|  total 12h00m|total 13h00m|" ] && check "running entry split across days up to now" ok || check "running entry split across days up to now" x "$out"

seed "{\"nextId\":4,\"entries\":[$(ent 1 a 2026-01-05T09:00:00Z '"2026-01-05T09:20:30Z"'),$(ent 2 a 2026-01-05T10:00:00Z '"2026-01-05T10:20:30Z"'),$(ent 3 a 2026-01-05T11:00:00Z '"2026-01-05T11:20:30Z"')]}"
out=$(run report --by day 2>&1 | tr '\n' '|')
[ "$out" = "2026-01-05|  a 1h01m|  total 1h01m|total 1h01m|" ] && check "by-day totals floor the sum" ok || check "by-day totals floor the sum" x "$out"

seed "{\"nextId\":2,\"entries\":[$(ent 1 a 2026-01-01T00:00:00Z '"2026-01-05T04:05:00Z"')]}"
out=$(run report 2>&1)
[ "$out" = $'a 100h05m\ntotal 100h05m' ] && check "durations of 100 hours or more" ok || check "durations of 100 hours or more" x "$out"

seed "{\"nextId\":2,\"entries\":[$(ent 1 a 2026-01-04T12:00:00Z '"2026-01-08T12:00:00Z"')]}"
out=$(run report --since 2026-01-05 --until 2026-01-06 2>&1)
[ "$out" = $'a 48h00m\ntotal 48h00m' ] && check "one entry clipped at both ends" ok || check "one entry clipped at both ends" x "$out"

seed "{\"nextId\":3,\"entries\":[$(ent 1 a 2026-01-05T09:00:00Z '"2026-01-05T10:00:00Z"'),$(ent 2 b 2026-01-05T11:00:00Z '"2026-01-05T11:30:00Z"')]}"
err=$(run amend 1 --end 13:00 2>&1); code=$?
[ $code -eq 2 ] && grep -q 'overlaps #2' <<<"$err" && check "amend that swallows a whole entry" ok || check "amend that swallows a whole entry" x "exit $code $err"

err=$(run amend 1 --end 25:00 2>&1); code=$?
clean_err $code "$err" && grep -q 'invalid time' <<<"$err" && check "amend hour 25 rejected" ok || check "amend hour 25 rejected" x "exit $code $err"

err=$(run amend 1 --end 2026-02-30T10:00Z 2>&1); code=$?
clean_err $code "$err" && grep -q 'invalid time' <<<"$err" && check "amend impossible date rejected" ok || check "amend impossible date rejected" x "exit $code $err"

err=$(run amend abc --end 10:30 2>&1); code=$?
clean_err $code "$err" && check "amend non-numeric id fails cleanly" ok || check "amend non-numeric id fails cleanly" x "exit $code $err"

err=$(run amend 1 2>&1); code=$?
clean_err $code "$err" && check "amend without --end fails cleanly" ok || check "amend without --end fails cleanly" x "exit $code $err"

err=$(run report --since 2>&1); code=$?
clean_err $code "$err" && check "--since without a value fails cleanly" ok || check "--since without a value fails cleanly" x "exit $code $err"

err=$(run report --by week 2>&1); code=$?
clean_err $code "$err" && check "--by week rejected" ok || check "--by week rejected" x "exit $code $err"

err=$(run toString 2>&1); code=$?
clean_err $code "$err" && check "unknown command 'toString' still rejected" ok || check "unknown command 'toString' still rejected" x "exit $code"

echo "battery: $pass ok, $fail fail"
