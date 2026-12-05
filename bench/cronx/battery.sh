#!/usr/bin/env bash
# Usage: battery.sh <repo>   runs battery_test.py against the repo; prints ok/FAIL per item and a total.
REPO=${1:?usage: battery.sh <repo>}
HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE" && REPO="$REPO" timeout 60 python3 -m unittest -v battery_test 2>&1 | awk '
  / \.\.\. ok$/ { sub(/ \(.*/, ""); print "ok    " $0; p++ }
  / \.\.\. (FAIL|ERROR)$/ { sub(/ \(.*/, ""); print "FAIL  " $0; f++ }
  END { printf "battery: %d ok, %d fail\n", p, f }'
