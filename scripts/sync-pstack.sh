#!/usr/bin/env bash
# Replace ./pstack with the Claude Code build of pstack from cursor/plugins.
# Usage: scripts/sync-pstack.sh [git ref]   (default: main)
# Then run: claude plugin marketplace update vskills && claude plugin update pstack@vskills
set -euo pipefail

ref="${1:-main}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

git clone --quiet --filter=blob:none --no-checkout https://github.com/cursor/plugins.git "$tmp/src"
git -C "$tmp/src" sparse-checkout set harness/pstack/claude-code
git -C "$tmp/src" checkout --quiet "$ref"

before="$(cat "$root/pstack/UPSTREAM" 2>/dev/null || echo none)"
rm -rf "$root/pstack"
cp -a "$tmp/src/harness/pstack/claude-code" "$root/pstack"
printf 'cursor/plugins %s harness/pstack/claude-code\n' "$(git -C "$tmp/src" rev-parse HEAD)" > "$root/pstack/UPSTREAM"

echo "before: $before"
echo "after:  $(cat "$root/pstack/UPSTREAM")"
echo "version: $(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' "$root/pstack/.claude-plugin/plugin.json")"
