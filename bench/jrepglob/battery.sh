#!/usr/bin/env bash
# Usage: battery.sh <repo>
HERE=$(cd "$(dirname "$0")" && pwd)
"$HERE/gotest.sh" "${1:?usage: battery.sh <repo>}" "$HERE/battery_test.go" '^TestBattery' | sed 's/^\([0-9]* ok\)/battery: \1/'
