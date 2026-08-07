#!/usr/bin/env python3
"""PreToolUse guard.

The last barrier when permission prompts are off. It sees the raw, undecomposed
command, which is what makes it able to catch things a `permissions.deny`
pattern provably cannot: Claude Code splits a command on shell operators before
matching, so a deny rule containing a pipe may never match anything at all. The
settings deny list is a statement of intent; this file is the barrier that holds.

PROTOCOL
    stdin   JSON with tool_name and tool_input
    exit 2  BLOCK, with the reason on stderr (the model reads it)
    exit 0  allow

    Any other exit code is treated by Claude Code as a NON-BLOCKING error and
    the tool call proceeds. So an exception in here fails OPEN. Everything below
    is wrapped for that reason, and unexpected failures deny rather than crash.

PATHS
    Resolved from CLAUDE_PROJECT_DIR, never from cwd. Claude Code does not chdir
    to the project root before firing a hook, and the Bash tool's cwd persists
    between calls — so a cwd-relative path breaks the moment a session cd's into
    a subdirectory, and stays broken. Using cwd would also both miss escapes
    (when cwd is above the project) and block legitimate writes (below it).

Customise DENY_COMMAND and PROTECTED_PATHS for your repository, then run
`make guard-test`. Adding a rule without adding an assertion is how this file
rots.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

# --------------------------------------------------------------------------
# what this repository will not do

# (pattern, reason). The reason is returned to the model, so make it actionable:
# say what to do instead, not merely that the door is shut.
DENY_COMMAND: list[tuple[str, str]] = [
    (r"\brm\s+(-[a-zA-Z]*\s+)*-[a-zA-Z]*[rR][a-zA-Z]*f|\brm\s+-fr\b",
     "recursive force delete. Remove specific paths, or move them aside."),
    (r"\bgit\s+push\s+(-f|--force)",
     "force push rewrites published history. Push a new commit instead."),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f|checkout\s+--\s+\.)",
     "this discards uncommitted work irrecoverably. Commit or stash first."),
    (r"\bgit\s+(rebase|filter-branch)\b",
     "history rewrite. If a rebase is genuinely wanted, a human should run it."),
    (r"\bgit\s+push\b(?!.*\S)|\bgit\s+push\s+\w+\s+(main|master)\b",
     "pushing to the default branch is publication. Push a named branch."),
    (r"\b(curl|wget)\b[^|]*\|\s*(ba)?sh",
     "piping a download into a shell. Fetch it, read it, then run it."),
    (r"\b(ba)?sh\s+-c\s+[\"']\$\(\s*(curl|wget)",
     "executing a fetched script inline. Fetch it, read it, then run it."),
    (r"\bsudo\b",
     "no elevation from an agent session."),
    (r"\bchmod\s+(-[a-zA-Z]+\s+)*777\b",
     "world-writable. Use the narrowest mode that works."),
    (r"\b(DROP|TRUNCATE)\s+(TABLE|SCHEMA|DATABASE)\b",
     "destructive DDL. Write a migration."),
    (r"\bgh\s+(repo\s+delete|release\s+delete)\b",
     "irreversible on a remote. A human should do this in the UI."),
    (r"\bterraform\s+(destroy|apply\s+.*-auto-approve)",
     "unattended infrastructure change. Plan, review, then apply."),
]

# Files that must never be edited by an agent, relative to the project root.
PROTECTED_PATHS: tuple[str, ...] = (
    ".claude/settings.json",
    ".claude/hooks/guard.py",
    "LICENSE",
)

# Directory prefixes an agent may never write into, relative to the project root.
PROTECTED_PREFIXES: tuple[str, ...] = (
    ".git/",
)

WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def project_root() -> Path:
    """The anchor. Never cwd — see the module docstring."""
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return Path(env).resolve()
    # Fall back to this file's location, which is correct by construction.
    return Path(__file__).resolve().parents[2]


def log(root: Path, verdict: str, detail: str) -> None:
    try:
        line = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')}\t{verdict}\t{detail}\n"
        (root / ".claude" / "hooks" / "guard.log").open("a", encoding="utf-8").write(line)
    except Exception:
        pass  # logging must never be the reason a guard fails


def block(root: Path, reason: str) -> None:
    print(f"BLOCKED by .claude/hooks/guard.py: {reason}", file=sys.stderr)
    log(root, "BLOCK", reason)
    sys.exit(2)


def check_command(root: Path, command: str) -> None:
    flat = " ".join(command.split())
    for pattern, reason in DENY_COMMAND:
        if re.search(pattern, flat, re.IGNORECASE):
            block(root, reason)


def check_write(root: Path, path_str: str) -> None:
    if not path_str:
        return
    p = Path(path_str)
    target = (p if p.is_absolute() else root / p).resolve()

    try:
        rel = target.relative_to(root)
    except ValueError:
        block(root, f"write outside the project root: {target}")
        return

    rel_s = str(rel)
    if rel_s in PROTECTED_PATHS:
        block(root, f"{rel_s} is protected. A human edits this file.")
    for prefix in PROTECTED_PREFIXES:
        if rel_s.startswith(prefix):
            block(root, f"{prefix} is not writable from a session.")


def main() -> int:
    root = project_root()
    try:
        payload = json.load(sys.stdin)
    except Exception:
        # Unparseable input means the contract changed. Deny: the alternative
        # is a guard that quietly stops guarding.
        block(root, "could not parse the hook payload")
        return 2

    tool = payload.get("tool_name", "")
    args = payload.get("tool_input", {}) or {}

    if tool == "Bash":
        check_command(root, args.get("command", "") or "")
    elif tool in WRITE_TOOLS:
        check_write(root, args.get("file_path") or args.get("notebook_path") or "")
        for edit in args.get("edits", []) or []:
            check_write(root, edit.get("file_path", ""))

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        # Never exit non-2 on an internal error: that is the fail-open path.
        print(f"BLOCKED: guard.py raised {exc!r}", file=sys.stderr)
        sys.exit(2)
