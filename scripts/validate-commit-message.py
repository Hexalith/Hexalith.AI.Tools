#!/usr/bin/env python3
"""Validate a proposed commit message with this revision's Builds guard."""

import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile


BUILDS = Path("references/Hexalith.Builds")
HOOK = '''#!/bin/sh
# Hexalith.AI.Tools opt-in commit-msg hook
root=$(git rev-parse --show-toplevel) || exit 1
validator="$root/scripts/validate-commit-message.py"
if [ ! -f "$validator" ]; then
    printf '%s\\n' 'Commit refused: this checkout lacks the Hexalith.AI.Tools commit-message validator.' >&2
    printf '%s\\n' 'Use a checkout with the validator or remove the shared opt-in hook as documented.' >&2
    exit 1
fi
exec python3 "$validator" "$1"
'''


def git_output(*arguments, cwd=None):
    return subprocess.check_output(
        ["git", "--no-replace-objects", *arguments], cwd=cwd, text=True
    ).rstrip("\r\n")


def checkout_root():
    root = Path(git_output("rev-parse", "--show-toplevel")).resolve()
    if root != Path(__file__).resolve().parents[1]:
        raise ValueError("Run this validator inside the checkout that owns it.")
    return root


def install_hook():
    checkout_root()
    configured = subprocess.run(["git", "config", "--get", "core.hooksPath"], stdout=subprocess.DEVNULL)
    if configured.returncode != 1:
        raise ValueError("Use your existing hook setup; this installer requires the default Git hooks directory.")
    common = Path(git_output("rev-parse", "--path-format=absolute", "--git-common-dir")).resolve()
    hook = Path(git_output("rev-parse", "--path-format=absolute", "--git-path", "hooks/commit-msg"))
    if hook.parent.resolve() != common / "hooks":
        raise ValueError("The default hooks directory resolves outside Git's common directory.")
    hook.parent.mkdir(parents=True, exist_ok=True)
    try:
        with hook.open("x", encoding="utf-8", newline="\n") as script:
            script.write(HOOK)
    except FileExistsError:
        raise ValueError(f"A commit-msg hook already exists at {hook}; it was not changed.") from None
    hook.chmod(0o755)
    print(f"Installed the commit-msg hook at {hook}.")


def validate(message):
    root = checkout_root()
    builds = root / BUILDS
    if not (builds / ".git").exists():
        raise ValueError(f"Initialize the committed Builds pin with git submodule update --init --checkout {BUILDS.as_posix()}.")
    revision = git_output("rev-parse", "--verify", f"HEAD:{BUILDS.as_posix()}", cwd=root)

    # Git hooks can inherit index and worktree settings for the parent checkout.
    local_git_keys = set(git_output("rev-parse", "--local-env-vars", cwd=root).splitlines())
    builds_env = {key: value for key, value in os.environ.items()
                  if key not in local_git_keys and not key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_"))}
    with tempfile.TemporaryDirectory(prefix="hexalith-commit-msg-") as temporary:
        scratch = Path(temporary)
        guard = scratch / "source"
        tools = scratch / "tools"
        tools.mkdir()
        # A dirty or merely differently checked out Builds tree is not the pin.
        with tempfile.TemporaryFile(dir=scratch) as archive:
            subprocess.run(
                ["git", "--no-replace-objects", "archive", "--format=tar", revision, "Github/lib", "Github/guard"],
                cwd=builds, env=builds_env, stdout=archive, check=True,
            )
            archive.seek(0)
            with tarfile.open(fileobj=archive) as source:
                source.extractall(guard, filter="data")

        sys.path.insert(0, str(guard / "Github/lib"))
        from guard_tools import ExpectedStateError, Tools

        try:
            Tools(tools).lint_message(message, "candidate")
        except ExpectedStateError as error:
            raise ValueError("\n".join(error.diagnostics)) from None


def main():
    if len(sys.argv) != 2:
        print("Usage: validate-commit-message.py <message-file> | --install-hook", file=sys.stderr)
        return 2
    try:
        if sys.argv[1] == "--install-hook":
            install_hook()
            return 0
        validate(Path(sys.argv[1]).read_bytes().decode("utf-8"))
    except (OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError) as error:
        print(f"Commit message validation failed: {error}", file=sys.stderr)
        return 1
    print("Commit message validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
