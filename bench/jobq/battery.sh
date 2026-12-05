#!/usr/bin/env bash
# Usage: battery.sh <repo>   runs battery.test.js against the repo; prints ok/FAIL per item and a total.
REPO=${1:?usage: battery.sh <repo>}
HERE=$(cd "$(dirname "$0")" && pwd)
REPO="$REPO" node --test --test-reporter=tap --test-timeout=5000 "$HERE/battery.test.js" 2>&1 | awk '
  /^ok [0-9]+ - /     { sub(/^ok [0-9]+ - /, ""); print "ok    " $0; p++ }
  /^not ok [0-9]+ - / { sub(/^not ok [0-9]+ - /, ""); print "FAIL  " $0; f++ }
  END { printf "battery: %d ok, %d fail\n", p, f }'
