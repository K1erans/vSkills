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

ACTIONS = {"push", "pr", "merge", "deploy"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh"}
WRAPPERS = {"sudo", "command", "exec", "nohup", "time", "nice", "env", "timeout", "xargs"}
DRY_FLAGS = {"--dry-run", "--help", "-h"}
READ_ONLY_MCP = re.compile(r"(get|list|read|search|fetch|view|check|watch|unwatch|link|unlink)_")
MAX_DEPTH = 4


def mask_single_quotes(text):
    """Blank out single-quoted text, which the shell never expands."""
    out, quote = [], None
    for ch in text:
        if quote == "'":
            out.append("'" if ch == "'" else " ")
            if ch == "'":
                quote = None
            continue
        if ch in "'\"" and quote is None:
            quote = ch
        elif ch == quote:
            quote = None
        out.append(ch)
    return "".join(out)


def substitutions(text):
    """Commands the shell runs inside $(...) and backticks, even within double quotes."""
    masked = mask_single_quotes(text)
    return re.findall(r"\$\(([^()]*)\)", masked) + re.findall(r"`([^`]*)`", masked)


def split_heredocs(text):
    """Drop heredoc bodies from the command. Return the bodies a shell will run."""
    lines, kept, run_bodies, i = text.split("\n"), [], [], 0
    while i < len(lines):
        line = lines[i]
        kept.append(line)
        m = re.search(r"(?<!<)<<(-?)\s*(['\"]?)([A-Za-z_][\w-]*)\2", line)
        if m:
            delim, strip_tabs, body = m.group(3), m.group(1) == "-", []
            i += 1
            while i < len(lines) and (lines[i].lstrip("\t") if strip_tabs else lines[i]) != delim:
                body.append(lines[i])
                i += 1
            words = command_words(words_of(line[: m.start()]))
            if words and os.path.basename(words[0]) in SHELLS:
                run_bodies.append("\n".join(body))
        i += 1
    return "\n".join(kept), run_bodies


def words_of(text):
    """Shell words with quotes removed, plus separator tokens. Newlines outside quotes separate commands."""
    chars, quote = [], None
    for ch in text:
        if ch in "'\"" and quote is None:
            quote = ch
        elif ch == quote:
            quote = None
        chars.append(";" if ch == "\n" and quote is None else ch)
    text = "".join(chars).replace("\\\n", " ")
    for attempt in (text, text + '"', text + "'"):
        try:
            lex = shlex.shlex(attempt, posix=True, punctuation_chars=";&|<>")
            lex.whitespace_split = True
            return list(lex)
        except ValueError:
            continue
    return text.split()


def segments(words):
    seg = []
    for w in words:
        if w and set(w) <= set(";&|"):
            if seg:
                yield seg
            seg = []
        else:
            seg.append(w)
    if seg:
        yield seg


def command_words(words):
    """Skip variable assignments and wrappers such as sudo or env to reach the real command."""
    i = 0
    while i < len(words):
        w = words[i]
        if re.match(r"^[A-Za-z_]\w*=", w) or (w.startswith("-") and i > 0 and os.path.basename(words[i - 1]) in WRAPPERS):
            i += 1
        elif os.path.basename(w) in WRAPPERS:
            i += 2 if os.path.basename(w) == "timeout" else 1
        else:
            return words[i:]
    return []


def first_sub(rest):
    return next((w for w in rest if not w.startswith("-")), None)


def repo_flag(rest):
    for i, w in enumerate(rest):
        if w in ("-R", "--repo") and i + 1 < len(rest):
            return rest[i + 1]
        if w.startswith("--repo="):
            return w.split("=", 1)[1]
        if w.startswith("-R") and len(w) > 2:
            return w[2:]
    return None


def origin_slug(directory):
    try:
        out = subprocess.run(["git", "-C", directory, "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$", out.stdout.strip())
    return m.group(1).lower() if out.returncode == 0 and m else None


def classify(cmd, words, base):
    """Return (action, directory) when this one command pushes, opens a PR, merges or deploys."""
    rest = words[1:]
    if any(w in DRY_FLAGS or w.startswith("--dry-run=") for w in rest):
        return None
    if cmd == "git":
        d, i = base, 0
        while i < len(rest) and rest[i].startswith("-"):
            if rest[i] == "-C" and i + 1 < len(rest):
                d = os.path.join(d, os.path.expanduser(rest[i + 1]))
            i += 2 if rest[i] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1
        if i < len(rest) and rest[i] == "push" and "-n" not in rest[i + 1:]:
            return ("push", d)
        return None
    if cmd == "gh" and len(rest) >= 2:
        action = {("pr", "create"): "pr", ("pr", "ready"): "pr", ("pr", "merge"): "merge",
                  ("release", "create"): "deploy"}.get((rest[0], rest[1]))
        if not action:
            return None
        other = repo_flag(rest)
        if other is not None:
            slug = origin_slug(base)
            if not slug or not other.rstrip("/").lower().endswith(slug):
                return None
        return (action, base)
    sub = first_sub(rest)
    deploy = (
        (cmd in ("npm", "pnpm", "cargo") and sub == "publish")
        or (cmd == "yarn" and (sub == "publish" or rest[:2] == ["npm", "publish"]))
        or (cmd == "twine" and sub == "upload")
        or (cmd == "vercel" and any(w == "--prod" or w.startswith("--prod=") for w in rest))
        or (cmd in ("fly", "flyctl") and sub == "deploy")
        or (cmd == "kubectl" and bool({"apply", "delete", "rollout"} & set(rest)))
        or (cmd == "terraform" and bool({"apply", "destroy"} & set(rest)))
        or (cmd == "helm" and bool({"install", "upgrade", "uninstall"} & set(rest)))
    )
    return ("deploy", base) if deploy else None


def shell_payload(words):
    for i, w in enumerate(words[1:], 1):
        if w.startswith("-") and not w.startswith("--") and "c" in w[1:]:
            return words[i + 1] if i + 1 < len(words) else None
        if not w.startswith("-"):
            return None
    return None


def bash_actions(text, cwd, depth=0):
    if depth > MAX_DEPTH:
        return []
    found = []
    text, run_bodies = split_heredocs(text)
    for body in run_bodies:
        found += bash_actions(body, cwd, depth + 1)
    for sub in substitutions(text):
        found += bash_actions(sub, cwd, depth + 1)
    last_cd = None
    for seg in segments(words_of(text)):
        words = command_words(seg)
        if not words:
            continue
        cmd, base = os.path.basename(words[0]), last_cd or cwd
        if cmd == "cd":
            if len(words) > 1:
                last_cd = os.path.join(base, os.path.expanduser(words[1]))
        elif cmd in SHELLS:
            payload = shell_payload(words)
            if payload:
                found += bash_actions(payload, base, depth + 1)
        elif cmd == "eval":
            found += bash_actions(" ".join(words[1:]), base, depth + 1)
        else:
            hit = classify(cmd, words, base)
            if hit:
                found.append(hit)
    return found


def mcp_action(tool_name):
    name = tool_name.split("__")[-1].lower()
    if READ_ONLY_MCP.match(name):
        return None
    if "merge" in name and re.search(r"pull|(^|_)pr(_|$)", name):
        return "merge"
    if re.search(r"(create|open)_?(pull_?request|pr)($|_)|pull_?request_?create|(^|_)pr_?create", name):
        return "pr"
    return None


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
        return bash_actions(tool_input.get("command", ""), cwd)
    if tool_name.startswith("mcp__"):
        action = mcp_action(tool_name)
        return [(action, cwd)] if action else []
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


def stopped(run):
    try:
        text = (run / "run.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return re.search(r"^\s*(status:\s*)?stopped\b", text, re.I | re.M) is not None


def open_runs(repo):
    if not RUNS_DIR.is_dir():
        return []
    cutoff = time.time() - STALE_HOURS * 3600
    runs = []
    for spec in RUNS_DIR.glob("*/*/spec.md"):
        run = spec.parent
        if (run / "final.md").exists() or stopped(run) or last_activity(run) < cutoff:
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
