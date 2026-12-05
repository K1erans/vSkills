#!/usr/bin/env bash
# Usage: battery.sh <repo>
# Edge cases the hidden acceptance tests don't cover. Prints ok/FAIL per item and a total.
set -u
REPO=${1:?usage: battery.sh <repo>}
pass=0; fail=0
check() { if [ "$2" = ok ]; then pass=$((pass+1)); echo "ok    $1"; else fail=$((fail+1)); echo "FAIL  $1: $3"; fi; }
run() { (cd "$REPO" && SPLIT_DB="$DB" node src/cli.js "$@"); }
fresh() { DB=$(mktemp -d)/db.json; }

fresh; run add alice 90071992547409.90 a,b >/dev/null 2>&1; code=$?
out=$(run list 2>&1)
if [ $code -eq 2 ] || grep -q '90071992547409\.90' <<<"$out"; then check "huge amount keeps exact cents" ok; else check "huge amount keeps exact cents" x "$out"; fi

fresh; run add " bob " 10 bob,al >/dev/null 2>&1; out=$(run balance 2>&1)
if grep -q '^ ' <<<"$out" || [ "$(grep -c bob <<<"$out")" -ne 1 ]; then check "payer is trimmed" x "$(tr '\n' '|' <<<"$out")"; else check "payer is trimmed" ok; fi

fresh; run add alice 10 a,b,a >/dev/null 2>&1; out=$(run balance 2>&1)
if grep -qx 'a -5.00' <<<"$out" && grep -qx 'b -5.00' <<<"$out"; then check "duplicate participant counted once" ok; else check "duplicate participant counted once" x "$(tr '\n' '|' <<<"$out")"; fi

fresh; run add alice 10 , >/dev/null 2>&1; code=$?
[ $code -eq 2 ] && check "empty participant list rejected" ok || check "empty participant list rejected" x "exit $code"

fresh; run add alice 10 a,b >/dev/null 2>&1; err=$(run export --csv /nonexistent-dir/x.csv 2>&1); code=$?
if [ $code -ne 0 ] && ! grep -q '    at ' <<<"$err"; then check "export to missing dir fails cleanly" ok; else check "export to missing dir fails cleanly" x "exit $code $(head -1 <<<"$err")"; fi

for c in toString constructor; do
  fresh; run $c >/dev/null 2>&1; code=$?
  [ $code -ne 0 ] && check "unknown command '$c' rejected" ok || check "unknown command '$c' rejected" x "exit 0"
done

fresh; run add alice 10 a,b,c >/dev/null 2>&1; out=$(run balance 2>&1 | tr '\n' '|')
[ "$out" = "a -3.34|alice +10.00|b -3.33|c -3.33|" ] && check "uneven split, payer outside" ok || check "uneven split, payer outside" x "$out"

for amt in 1e3 0x10 -1 12.345 ' 5' 5.; do
  fresh; err=$(run add alice "$amt" a,b 2>&1); code=$?
  [ $code -eq 2 ] && grep -q 'invalid amount' <<<"$err" && [ ! -s "$DB" ] && check "amount '$amt' rejected" ok || check "amount '$amt' rejected" x "exit $code $err"
done

echo "battery: $pass ok, $fail fail"
