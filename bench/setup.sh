#!/usr/bin/env bash
# Usage: bench/setup.sh <task> <arm> [vstack-dir]
# Makes a fresh repo and run folder for one arm of a bench task, then prints the orchestrator kickoff.
set -euo pipefail
TASK=${1:?usage: setup.sh <task> <arm> [vstack-dir]}; ARM=${2:?usage: setup.sh <task> <arm> [vstack-dir]}
HERE=$(cd "$(dirname "$0")" && pwd); T=$HERE/$TASK
[ -d "$T/base" ] || { echo "no such task: $TASK" >&2; exit 1; }
VSTACK=${3:-$(cd "$HERE/../vstack" && pwd)}
REPO=$HOME/dev/playground/vstack-bench/$TASK-$ARM
RUN_ID=$(date +%Y%m%d-%H%M)-$TASK
RUN=$HOME/.claude/vstack/runs/$TASK-$ARM/$RUN_ID
[ -e "$REPO" ] && { echo "exists: $REPO (remove it first)" >&2; exit 1; }
mkdir -p "$REPO" "$RUN/research"
cp -r "$T/base/." "$REPO/"
export GIT_AUTHOR_DATE=2026-01-01T00:00:00Z GIT_COMMITTER_DATE=2026-01-01T00:00:00Z
git -C "$REPO" init -q -b main
git -C "$REPO" add -A
git -C "$REPO" -c user.name=bench -c user.email=bench@example.invalid commit -q -m "chore: initial $TASK"
BASE=$(git -C "$REPO" rev-parse --short HEAD)
sed "s#{{REPO}}#$REPO#g; s#{{BASE}}#$BASE#; s#{{RUN_ID}}#$RUN_ID#; s#{{DATE}}#$(date +%F)#" "$T/spec.md" > "$RUN/spec.md"
cat <<KICK
Read $VSTACK/skills/orchestrate/SKILL.md before anything else.
Run: $RUN
vstack: $VSTACK
substrate: t3

Benchmark note: the run's repo is $REPO. Work only there, and tell every worker the absolute repo path. Don't use Agent isolation:"worktree" (it would worktree the session's project); use \`git -C <repo> worktree add\` if you need one. Never write outside the repo and the run folder.
KICK
