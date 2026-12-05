#!/usr/bin/env bash
# Vendor the Matt Pocock skills that vstack's main session runs into vstack/mattpocock.
# Like vstack/pstack, they are a library: read as files by tier 1, never slash commands.
# Usage: scripts/sync-mattpocock.sh [git ref]   (default: main)
# Then run: claude plugin marketplace update vskills && claude plugin update vstack@vskills
set -euo pipefail

ref="${1:-main}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dest="$root/vstack/mattpocock"
skills=(productivity/grilling engineering/domain-modeling engineering/to-spec engineering/codebase-design engineering/improve-codebase-architecture)
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

git clone --quiet --filter=blob:none --no-checkout https://github.com/mattpocock/skills.git "$tmp/src"
git -C "$tmp/src" sparse-checkout set --no-cone LICENSE package.json "${skills[@]/#/skills/}"
git -C "$tmp/src" checkout --quiet "$ref"

before="$(cat "$dest/UPSTREAM" 2>/dev/null || echo none)"
rm -rf "$dest"
mkdir -p "$dest/skills"
cp "$tmp/src/LICENSE" "$dest/LICENSE"
for s in "${skills[@]}"; do
  cp -a "$tmp/src/skills/$s" "$dest/skills/$(basename "$s")"
  rm -rf "$dest/skills/$(basename "$s")/agents"
done
version="$(sed -n 's/^  "version": *"\([^"]*\)".*/\1/p' "$tmp/src/package.json")"
printf 'mattpocock/skills %s %s\n' "$(git -C "$tmp/src" rev-parse HEAD)" "$version" > "$dest/UPSTREAM"

echo "before: $before"
echo "after:  $(cat "$dest/UPSTREAM")"
