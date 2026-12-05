#!/usr/bin/env bash
# Usage: bench/score.sh <task> <arm|repo-path>   commits, diff size, own tests, hidden acceptance tests, edge battery
set -u
TASK=${1:?usage: score.sh <task> <arm|repo-path>}; ARM=${2:?usage: score.sh <task> <arm|repo-path>}
HERE=$(cd "$(dirname "$0")" && pwd); T=$HERE/$TASK
case $ARM in /*) REPO=$ARM ;; *) REPO=$HOME/dev/playground/vstack-bench/$TASK-$ARM ;; esac
echo "== $TASK $ARM ($REPO)"
if git -C "$REPO" rev-parse 2>/dev/null; then
  BASE=$(git -C "$REPO" rev-parse -q --verify bench-base || git -C "$REPO" rev-list --max-parents=0 HEAD)
  git -C "$REPO" log --oneline "$BASE"..HEAD | cat
  git -C "$REPO" diff --shortstat "$BASE"..HEAD
fi
echo "-- own tests"
if [ -f "$REPO/go.mod" ]; then (cd "$REPO" && go test ./... -count=1 2>&1 | grep -cE "^ok" | sed 's/^/packages ok: /'; go test ./... -count=1 2>&1 | grep -E "^(FAIL|---)" | head -5)
elif [ -f "$REPO/package.json" ]; then (cd "$REPO" && npm test 2>&1 | grep -E "^ℹ (pass|fail)")
else (cd "$REPO" && python3 -m unittest discover -s tests -t . 2>&1 | tail -3 | grep -E "^Ran|^OK|^FAILED"); fi
echo "-- acceptance"
if [ -f "$T/accept_test.go" ]; then "$T/gotest.sh" "$REPO" "$T/accept_test.go" '^TestAccept' | grep -E "^FAIL|^BUILD|ok, "
elif [ -f "$T/accept.test.js" ]; then REPO="$REPO" node --test "$T/accept.test.js" 2>&1 | grep -E "^ℹ (pass|fail)|^not ok"
else (cd "$T" && REPO="$REPO" python3 -m unittest accept_test 2>&1 | grep -E "^Ran|^OK|^FAILED"); fi
echo "-- battery";      "$T/battery.sh" "$REPO" | grep -E "^FAIL|^battery"
[ -f "$T/fuzz.py" ] && { echo "-- fuzz"; REPO="$REPO" python3 "$T/fuzz.py" | tail -1; find "$T" -name __pycache__ -exec rm -rf {} + 2>/dev/null; }
git -C "$REPO" rev-parse 2>/dev/null && { echo "-- dirty files"; git -C "$REPO" status --short | head; }
