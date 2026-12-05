#!/usr/bin/env bash
# Usage: gotest.sh <repo> <test-file> <run-regex>
# Copies a hidden Go test file into <repo>/walk, runs it, prints ok/FAIL per test and a total, then removes it.
REPO=${1:?}; FILE=${2:?}; RUN=${3:?}
DEST="$REPO/walk/zz_hidden_$(basename "$FILE")"
cp "$FILE" "$DEST"
trap 'rm -f "$DEST"' EXIT
(cd "$REPO" && REPO="$REPO" timeout 120 go test ./walk -count=1 -run "$RUN" -v 2>&1) | awk '
  /^--- PASS: / { print "ok    " $3; p++ }
  /^--- FAIL: / { print "FAIL  " $3; f++ }
  /^(# |.*\.go:[0-9]+:[0-9]+: )/ && !/^---/ { print "BUILD " $0; b++ }
  END { printf "%d ok, %d fail%s\n", p, f, (b ? ", build errors" : "") }'
