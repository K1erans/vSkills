#!/usr/bin/env bash
# Usage: bench/score.sh <task> <arm|repo-path>   commits, diff size, own tests, hidden acceptance tests, edge battery
set -u
TASK=${1:?usage: score.sh <task> <arm|repo-path>}; ARM=${2:?usage: score.sh <task> <arm|repo-path>}
HERE=$(cd "$(dirname "$0")" && pwd); T=$HERE/$TASK
case $ARM in /*) REPO=$ARM ;; *) REPO=$HOME/dev/playground/vstack-bench/$TASK-$ARM ;; esac
echo "== $TASK $ARM ($REPO)"
if git -C "$REPO" rev-parse 2>/dev/null; then
  BASE=$(git -C "$REPO" rev-list --max-parents=0 HEAD)
  git -C "$REPO" log --oneline "$BASE"..HEAD | cat
  git -C "$REPO" diff --shortstat "$BASE"..HEAD
fi
echo "-- own tests";    (cd "$REPO" && npm test 2>&1 | grep -E "^ℹ (pass|fail)")
echo "-- acceptance";   REPO="$REPO" node --test "$T/accept.test.js" 2>&1 | grep -E "^ℹ (pass|fail)|^not ok"
echo "-- battery";      "$T/battery.sh" "$REPO" | grep -E "^FAIL|^battery"
git -C "$REPO" rev-parse 2>/dev/null && { echo "-- dirty files"; git -C "$REPO" status --short | head; }
