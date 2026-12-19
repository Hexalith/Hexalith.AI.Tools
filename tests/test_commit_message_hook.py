"""Exercise the local hook with real Git and an isolated guard fixture."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from textwrap import dedent
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate-commit-message.py"
VALID = "docs: explain the local hook\n\nExact body.\n"


class CommitMessageHookTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
        self.root = Path(scratch.name) / "module with spaces"
        self.root.mkdir()
        self.script_path = self.root / "scripts/validate-commit-message.py"
        self.script_path.parent.mkdir()
        shutil.copyfile(SCRIPT, self.script_path)
        self.builds = self.root / "references/Hexalith.Builds"
        self.builds.mkdir(parents=True)
        for repository in (self.root, self.builds):
            self.git("init", "-q", cwd=repository)
            self.git("config", "user.name", "Hook Test", cwd=repository)
            self.git("config", "user.email", "hook@example.invalid", cwd=repository)
            self.git("config", "commit.gpgsign", "false", cwd=repository)

        guard = self.builds / "Github/lib/guard_tools.py"
        guard.parent.mkdir(parents=True)
        guard.write_text(dedent(f'''\
            class ExpectedStateError(ValueError):
                diagnostics = ("test-exact-message",)

            class Tools:
                def __init__(self, path):
                    assert path.is_dir()

                def lint_message(self, message, identity):
                    assert identity == "candidate"
                    if message != {VALID!r}:
                        raise ExpectedStateError()
            '''), encoding="utf-8")
        guard_data = self.builds / "Github/guard/fixture"
        guard_data.parent.mkdir(parents=True)
        guard_data.touch()
        self.git("add", "Github", cwd=self.builds)
        self.git("commit", "-qm", "test: pin the fixture guard", cwd=self.builds)
        self.git("-c", "advice.addEmbeddedRepo=false", "add", "references/Hexalith.Builds")
        self.git("commit", "-qm", "test: record the fixture pin")
        self.git("add", "scripts")
        self.git("commit", "-qm", "test: record the validator")
        guard.write_text('raise RuntimeError("Not the pinned guard")\n', encoding="utf-8")

    def git(self, *args, cwd=None, check=True):
        return subprocess.run(["git", *args], cwd=cwd or self.root, check=check,
                              capture_output=True, text=True, env=self.env)

    def script(self, *args):
        return subprocess.run([sys.executable, str(self.script_path), *args], cwd=self.root,
                              capture_output=True, text=True, env=self.env)

    def test_commit_uses_the_pinned_guard_and_preserves_a_rejected_head(self):
        self.assertEqual(self.script("--install-hook").returncode, 0)
        self.assertTrue((self.root / ".git/hooks/commit-msg").is_file())
        message = self.root / "message.txt"
        message.write_bytes(VALID.encode())
        self.git("commit", "--allow-empty", "-F", str(message))
        accepted = self.git("rev-parse", "HEAD").stdout
        self.assertEqual(self.git("log", "-1", "--format=%B").stdout, VALID + "\n")

        message.write_bytes((VALID + "Extra body.\n").encode())
        rejected = self.git("commit", "--allow-empty", "-F", str(message), check=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn("test-exact-message", rejected.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD").stdout, accepted)

    def test_install_preserves_existing_default_hook(self):
        hook = self.root / ".git/hooks/commit-msg"
        hook.write_bytes(b"#!/bin/sh\nexit 0\n")
        result = self.script("--install-hook")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already exists", result.stderr)
        self.assertEqual(hook.read_bytes(), b"#!/bin/sh\nexit 0\n")

    def test_install_refuses_configured_hooks_path(self):
        self.git("config", "core.hooksPath", "custom hooks")
        result = self.script("--install-hook")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires the default Git hooks directory", result.stderr)
        self.assertFalse((self.root / "custom hooks").exists())

    def test_install_refuses_a_different_checkout(self):
        result = subprocess.run([sys.executable, str(self.script_path), "--install-hook"],
                                cwd=self.builds, capture_output=True, text=True, env=self.env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("inside the checkout that owns it", result.stderr)
        self.assertFalse((self.builds / ".git/hooks/commit-msg").exists())

    def test_shared_hook_dispatches_to_the_linked_checkout(self):
        self.assertEqual(self.script("--install-hook").returncode, 0)
        linked = self.root.parent / "linked checkout"
        self.git("worktree", "add", "--detach", str(linked))
        self.git("clone", "--shared", str(self.builds), str(linked / "references/Hexalith.Builds"))
        (self.script_path).unlink()
        message = linked / "message.txt"
        message.write_bytes(VALID.encode())
        self.git("commit", "--allow-empty", "-F", str(message), cwd=linked)
        self.assertEqual(self.git("log", "-1", "--format=%B", cwd=linked).stdout, VALID + "\n")

    def test_shared_hook_refuses_a_linked_checkout_without_the_validator(self):
        self.assertEqual(self.script("--install-hook").returncode, 0)
        linked = self.root.parent / "older linked checkout"
        self.git("worktree", "add", "--detach", str(linked), "HEAD^")
        original = self.git("rev-parse", "HEAD", cwd=linked).stdout
        message = linked / "message.txt"
        message.write_bytes(VALID.encode())
        rejected = self.git("commit", "--allow-empty", "-F", str(message), cwd=linked, check=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn("this checkout lacks the Hexalith.AI.Tools commit-message validator", rejected.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=linked).stdout, original)

    def test_missing_builds_checkout_refuses_validation(self):
        (self.builds / ".git").rename(self.builds / "git-backup")
        message = self.root / "message.txt"
        message.write_bytes(VALID.encode())
        result = self.script(str(message))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("git submodule update --init --checkout references/Hexalith.Builds", result.stderr)


if __name__ == "__main__":
    unittest.main()
