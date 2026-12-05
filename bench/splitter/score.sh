#!/usr/bin/env bash
# Usage: score.sh <arm>   commits, diff size, own tests, hidden acceptance tests, edge battery
set -u
ARM=${1:?usage: score.sh <arm>}
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$HOME/dev/playground/vstack-bench/splitter-$ARM
BASE=$(git -C "$REPO" rev-list --max-parents=0 HEAD)
echo "== arm $ARM ($REPO)"
git -C "$REPO" log --oneline "$BASE"..HEAD | cat
git -C "$REPO" diff --shortstat "$BASE"..HEAD
echo "-- own tests";    (cd "$REPO" && npm test 2>&1 | grep -E "^ℹ (pass|fail)")
echo "-- acceptance";   REPO="$REPO" node --test "$HERE/accept.test.js" 2>&1 | grep -E "^ℹ (pass|fail)|^not ok"
echo "-- battery";      "$HERE/battery.sh" "$REPO" | grep -E "^FAIL|^battery"
echo "-- dirty files";  git -C "$REPO" status --short | head
