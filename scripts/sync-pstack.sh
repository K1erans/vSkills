#!/usr/bin/env bash
# Replace vstack/pstack with the Claude Code build of pstack from cursor/plugins.
# pstack is a library inside vstack: its skills are read as files by the tiers and never
# registered as slash commands, because the plugin loader only scans vstack/skills/.
# Usage: scripts/sync-pstack.sh [git ref]   (default: main)
# Then run: claude plugin marketplace update vskills && claude plugin update vstack@vskills
set -euo pipefail

ref="${1:-main}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dest="$root/vstack/pstack"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

git clone --quiet --filter=blob:none --no-checkout https://github.com/cursor/plugins.git "$tmp/src"
git -C "$tmp/src" sparse-checkout set harness/pstack/claude-code
git -C "$tmp/src" checkout --quiet "$ref"

before="$(cat "$dest/UPSTREAM" 2>/dev/null || echo none)"
rm -rf "$dest"
cp -a "$tmp/src/harness/pstack/claude-code" "$dest"
printf 'cursor/plugins %s harness/pstack/claude-code\n' "$(git -C "$tmp/src" rev-parse HEAD)" > "$dest/UPSTREAM"

# comment-sicko is a pure persona with no paths, so vstack ships an unchanged copy.
# poteto-agent is not copied: vstack/agents/poteto-agent.md is a hand-written wrapper.
cp "$dest/agents/comment-sicko.md" "$root/vstack/agents/comment-sicko.md"

echo "before:  $before"
echo "after:   $(cat "$dest/UPSTREAM")"
echo "version: $(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' "$dest/.claude-plugin/plugin.json")"
echo "Check vstack/reference/tiers.md against any skills pstack added, renamed or removed:"
ls "$dest/skills" | grep -v '^principle-' | tr '\n' ' '; echo
