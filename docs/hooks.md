# Hooks, and how they fail

Three behaviours of Claude Code's hook system determine everything about how the
guard in this template is written. Each of them fails in a way that produces no
error message.

## 1. A broken hook fails open

A hook command that cannot be found exits `127`. Claude Code treats **any exit
code other than 2** as a non-blocking error — the tool call proceeds.

So the barrier disappearing looks exactly like the barrier working. There is no
red text, no refusal, nothing in the transcript. If you are running with
permission prompts off, that was the only barrier.

Consequences, all of which this template implements:

- `guard.py` wraps its own body and exits `2` on an internal exception. A guard
  that crashes must deny, not disappear.
- Unparseable hook input denies. A changed contract is not a reason to stop
  guarding.
- `preflight.sh` runs at `SessionStart`, invokes the guard from `/`, and shouts
  if it does not return `2`. It cannot block a session; being loud is its whole
  job.

## 2. Hooks do not run from the project root

Claude Code does not `chdir` to the project root before firing a hook, and the
Bash tool's working directory **persists between calls**. So a bare relative path
like `.claude/hooks/guard.py` works until a session `cd`s into a subdirectory,
and then stays broken for the rest of that session.

Every hook command here is anchored:

    "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/guard.py\""

`guard.py` resolves its own paths from `CLAUDE_PROJECT_DIR` too, not from
`Path.cwd()`. Using cwd would both miss escapes — when cwd is above the project,
a write outside it looks inside — and block legitimate writes when cwd is below.

`doctor.py` reports an unanchored hook as a blocking finding, and the self-test
asserts the guard still blocks when run from `/` and with the variable unset.

## 3. Hook configuration is snapshotted at session start

Editing `settings.json` mid-session does nothing. This is deliberate: it stops a
session injecting a new hook into itself.

The failure it produces is confusing rather than loud. You fix a hook, watch the
old behaviour continue, and reasonably conclude the fix was wrong. It was not.
**Edit, then restart.** The preflight line at the top of the next session is the
fastest confirmation the fix took.

## Why the deny list is not enough

`permissions.deny` rules are matched against a command **after** it is decomposed
on shell operators. A rule containing a pipe:

    "Bash(curl:* | sh)"

may therefore never match anything. It reads like protection and is not.

The guard sees the raw, undecomposed command, which is why the pipe-to-shell
rules live there. Keep the deny entries anyway — they are a statement of intent,
and they catch the simple cases earlier — but do not rely on any rule containing
`|`, `;`, `&`, or `$(`. `doctor.py` flags those.

## Adding a rule

1. Add the pattern to `DENY_COMMAND` or `PROTECTED_PATHS` in `guard.py`, with a
   reason that says what to do instead. The model reads that string.
2. Add a `must_block` assertion to `guard-selftest.sh`.
3. Add a `must_allow` for the nearby legitimate case. This matters as much: a
   guard that blocks ordinary work gets switched off, and then nothing is
   guarded.
4. Run `bash .claude/hooks/guard-selftest.sh`.
5. Restart the session.

## What a guard cannot do

It sees one tool call at a time. It cannot judge intent, cannot see that three
allowed operations combine into something you would not want, and cannot tell a
legitimate `git push` from one you will regret. It is a floor, not a reviewer.

Treat a block as information about scope rather than an obstacle. Rewriting a
command to slip past it is the one move that turns a floor into nothing.
