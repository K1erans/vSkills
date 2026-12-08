"""Tests for the vstack guard hook. Run: python3 -m unittest discover -s vstack/hooks"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard  # noqa: E402


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git("init", "-q", "-b", "main", cwd=self.repo)
        git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "init", cwd=self.repo)
        git("remote", "add", "origin", "https://github.com/acme/widgets.git", cwd=self.repo)
        self.worktree = self.tmp / "wt"
        git("worktree", "add", "-q", str(self.worktree), cwd=self.repo)
        self.repo = self.repo.resolve()
        self.run = self.tmp / "runs" / "repo" / "20261208-0000-test"
        self.run.mkdir(parents=True)
        self.write_spec("none")
        self.saved_runs_dir = guard.RUNS_DIR
        guard.RUNS_DIR = self.tmp / "runs"

    def tearDown(self):
        guard.RUNS_DIR = self.saved_runs_dir
        shutil.rmtree(self.tmp)

    def write_spec(self, allow):
        (self.run / "spec.md").write_text(
            f"# Spec\nrun: test · program: none · repo: {self.repo} · base: main@x\n\nAllow: {allow}\n"
        )

    def decide(self, command, cwd=None):
        return guard.decide({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(cwd or self.repo)})

    def assertBlocked(self, command, cwd=None):
        self.assertIsNotNone(self.decide(command, cwd), f"expected blocked: {command!r}")

    def assertAllowed(self, command, cwd=None):
        self.assertIsNone(self.decide(command, cwd), f"expected allowed: {command!r}")

    def test_real_pushes_prs_merges_and_deploys_stay_blocked(self):
        for command in [
            "git push origin main",
            "git push --force-with-lease",
            "echo hi; git push",
            'git commit -m "x" && git push',
            "x=$(git push 2>&1)",
            "gh pr create --fill",
            "gh pr merge 3",
            "gh pr merge 3 -R acme/widgets",
            "gh pr merge 3 --repo=github.com/acme/widgets",
            "kubectl -n prod apply -f x.yaml",
            "env FOO=1 npm publish",
            "sudo -E npm publish",
            "terraform -chdir=infra apply",
        ]:
            self.assertBlocked(command)

    def test_target_repo_is_found_from_elsewhere(self):
        self.assertBlocked(f"git -C {self.repo} push", cwd=self.tmp)
        self.assertBlocked(f"cd {self.repo} && gh pr merge 3", cwd=self.tmp)
        self.assertBlocked("npm publish", cwd=self.worktree)

    def test_commands_a_shell_runs_from_a_string_stay_blocked(self):
        for command in [
            'bash -c "git push"',
            "sh -lc 'git push origin main'",
            'zsh -c "cd . && gh pr merge 1"',
            'eval "git push"',
            "bash <<EOF\ngit push\nEOF",
        ]:
            self.assertBlocked(command)

    def test_quoted_text_is_not_a_command(self):
        for command in [
            'git commit -m "remember to git push later"',
            "git commit -m 'a; git push'",
            'grep -rn "git push" docs',
            'echo "then run gh pr create"',
            "cat <<EOF > notes.md\ngit push\nEOF",
            "cat <<'EOF'\ngh pr merge 3\nEOF",
            "echo 'run $(git push) later'",
        ]:
            self.assertAllowed(command)

    def test_dry_runs_and_help_are_allowed(self):
        for command in [
            "git push --dry-run",
            "git push -n origin main",
            "git push --help",
            "gh pr create --help",
            "kubectl apply --dry-run=client -f x.yaml",
            "npm publish --dry-run",
        ]:
            self.assertAllowed(command)

    def test_other_repos_and_local_work_are_allowed(self):
        self.assertAllowed("gh pr merge 3 -R someone/else")
        self.assertAllowed("git merge lane-a")
        self.assertAllowed("git status && git log --oneline")
        self.assertAllowed("git push", cwd=self.tmp)

    def test_mcp_tools(self):
        def mcp(name):
            return guard.decide({"tool_name": name, "tool_input": {}, "cwd": str(self.repo)})
        self.assertIsNotNone(mcp("mcp__github__merge_pull_request"))
        self.assertIsNotNone(mcp("mcp__t3-code__pull_request_create"))
        self.assertIsNotNone(mcp("mcp__github__create_pull_request"))
        self.assertIsNone(mcp("mcp__sheets__merge_cells"))
        self.assertIsNone(mcp("mcp__github__get_pull_request_merge_status"))
        self.assertIsNone(mcp("mcp__t3-code__link_pull_request"))
        self.assertIsNone(mcp("mcp__git__git_merge"))

    def test_allow_line_grants_only_what_it_names(self):
        self.write_spec("push")
        self.assertAllowed("git push")
        self.assertBlocked("gh pr merge 3")

    def test_finished_and_stopped_runs_do_not_block(self):
        (self.run / "run.md").write_text("substrate: t3\nstopped: 2026-12-08 21:00 by the user\n")
        self.assertAllowed("git push")
        (self.run / "run.md").write_text("substrate: t3\n")
        self.assertBlocked("git push")
        (self.run / "final.md").write_text("DONE\n")
        self.assertAllowed("git push")

    def test_bad_input_fails_open(self):
        self.assertIsNone(guard.decide({}))
        self.assertAllowed('git commit -m "unterminated')


if __name__ == "__main__":
    unittest.main()
