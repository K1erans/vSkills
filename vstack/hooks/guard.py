"""PreToolUse guard for vstack runs.

While a vstack run is open on a repo, block pushes, PRs, merges and deploys
there unless the run's spec grants them on its `Allow:` line. Fails open
(allows) when it can't tell which repo a command targets or no run is open.
"""

import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

RUNS_DIR = Path(os.environ.get("VSTACK_RUNS_DIR", Path.home() / ".claude" / "vstack" / "runs"))
STALE_HOURS = float(os.environ.get("VSTACK_GUARD_STALE_HOURS", "24"))

GIT_GLOBAL_OPT = r"(?:\s+(?:-C|-c|--git-dir|--work-tree)\s+\S+|\s+--?[\w-]+(?:=\S+)?)*"
BASH_RULES = [
    ("push", re.compile(r"\bgit" + GIT_GLOBAL_OPT + r"\s+push\b")),
    ("pr", re.compile(r"\bgh\s+pr\s+(?:create|ready)\b")),
    ("merge", re.compile(r"\bgh\s+pr\s+merge\b")),
    ("deploy", re.compile(
        r"\b(?:npm|pnpm|cargo)\s+publish\b|\byarn\s+(?:npm\s+)?publish\b|\btwine\s+upload\b"
        r"|\bgh\s+release\s+create\b|\bvercel\b[^;&|]*--prod\b|\bfly(?:ctl)?\s+deploy\b"
        r"|\bkubectl\s+(?:apply|delete|rollout)\b|\bterraform\s+(?:apply|destroy)\b"
        r"|\bhelm\s+(?:install|upgrade|uninstall)\b"
    )),
]
MCP_RULES = [
    ("merge", re.compile(r"merge", re.I)),
    ("pr", re.compile(r"pull_?request_?create|create_?pull_?request", re.I)),
]
ACTIONS = {"push", "pr", "merge", "deploy"}


def segments(command):
    return [s for s in re.split(r"&&|\|\||;|\||\n", command) if s.strip()]


def target_dir(segment, cwd, last_cd):
    try:
        words = shlex.split(segment)
    except ValueError:
        words = segment.split()
    if "-C" in words:
        i = words.index("-C")
        if i + 1 < len(words):
            return os.path.join(last_cd or cwd, os.path.expanduser(words[i + 1]))
    return last_cd or cwd


def repo_root(directory):
    try:
        out = subprocess.run(
            ["git", "-C", directory, "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0 or not out.stdout.strip():
        return None
    common = Path(out.stdout.strip())
    return str((common.parent if common.name == ".git" else common).resolve())


def actions_in(tool_name, tool_input, cwd):
    """Return [(action, directory)] for each guarded action the call would take."""
    if tool_name == "Bash":
        found, last_cd = [], None
        for seg in segments(tool_input.get("command", "")):
            m = re.match(r"\s*cd\s+(\S+)\s*$", seg)
            if m:
                last_cd = os.path.join(last_cd or cwd, os.path.expanduser(m.group(1).strip("'\"")))
                continue
            for action, rule in BASH_RULES:
                if rule.search(seg):
                    found.append((action, target_dir(seg, cwd, last_cd)))
        return found
    if tool_name.startswith("mcp__"):
        for action, rule in MCP_RULES:
            if rule.search(tool_name):
                return [(action, cwd)]
    return []


def spec_repo(spec_text):
    m = re.search(r"\brepo:\s*([^·\n]+)", spec_text)
    if not m:
        return None
    try:
        return str(Path(os.path.expanduser(m.group(1).strip())).resolve())
    except OSError:
        return None


def allowed(spec_text):
    m = re.search(r"^Allow:\s*(.*)$", spec_text, re.M)
    if not m:
        return set()
    return {w for w in re.split(r"[\s,]+", m.group(1).strip().lower()) if w in ACTIONS}


def last_activity(run):
    newest = 0.0
    for p in [run, *run.iterdir()]:
        try:
            newest = max(newest, p.stat().st_mtime)
            if p.is_dir():
                for q in p.iterdir():
                    newest = max(newest, q.stat().st_mtime)
        except OSError:
            pass
    return newest


def open_runs(repo):
    if not RUNS_DIR.is_dir():
        return []
    cutoff = time.time() - STALE_HOURS * 3600
    runs = []
    for spec in RUNS_DIR.glob("*/*/spec.md"):
        run = spec.parent
        if (run / "final.md").exists() or last_activity(run) < cutoff:
            continue
        try:
            text = spec.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if spec_repo(text) == repo:
            runs.append((run, allowed(text)))
    return runs


def decide(event):
    tool_name = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}
    cwd = event.get("cwd") or os.getcwd()
    for action, directory in actions_in(tool_name, tool_input, cwd):
        repo = repo_root(directory)
        if not repo:
            continue
        for run, grants in open_runs(repo):
            if action not in grants:
                return (
                    f"vstack guard blocked this {action} ({tool_name}). Run {run.name} is open on {repo}, "
                    f"and its spec's Allow line does not grant {action}. Pushing, opening PRs, merging and "
                    "deploying stay the user's unless the spec grants them. A worker says in its report what "
                    "it would have run. The orchestrator raises it as a Question in COORDINATOR.md. The main "
                    "session tells the user, who can run it in their own terminal or add it to the spec's "
                    f"Allow line ({run / 'spec.md'})."
                )
    return None


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    reason = decide(event)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
