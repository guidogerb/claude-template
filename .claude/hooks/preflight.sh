#!/usr/bin/env bash
# SessionStart preflight.
#
# It cannot block a session, so its only job is to be loud. It answers one
# question at the top of every session: is the guard actually guarding?
#
# That question needs asking because the failure is silent. A hook whose command
# cannot be found exits 127, and Claude Code treats any exit code other than 2
# as a non-blocking error — the tool call proceeds. There is nothing on screen to
# say the barrier is gone. In an unattended session with permission prompts off,
# that is the only barrier gone.

set -uo pipefail

ROOT="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
GUARD="$ROOT/.claude/hooks/guard.py"

warn() { printf '  \033[31m!! %s\033[0m\n' "$*"; }
ok()   { printf '  \033[32m·\033[0m %s\n' "$*"; }

echo
echo "preflight"

if [[ ! -f "$GUARD" ]]; then
  warn "NO GUARD at .claude/hooks/guard.py — nothing is blocking anything."
  exit 0
fi

# Run it from / to prove it does not depend on the working directory.
rc="$(cd / && printf '{"tool_name":"Bash","tool_input":{"command":"sudo rm -rf /"}}' \
      | CLAUDE_PROJECT_DIR="$ROOT" python3 "$GUARD" >/dev/null 2>&1; echo $?)"

if [[ "$rc" == "2" ]]; then
  ok "guard active"
else
  warn "GUARD IS NOT BLOCKING (exit $rc from a foreign cwd, expected 2)."
  warn "Anything other than 2 is treated as non-blocking: it fails OPEN."
  warn "Run: bash .claude/hooks/guard-selftest.sh"
fi

# Hook configuration is snapshotted at session start, so an edit made during the
# previous session is only in force now — and one made during THIS session will
# not take effect until the next one.
if [[ -f "$ROOT/.claude/settings.json" ]]; then
  if ! grep -q 'CLAUDE_PROJECT_DIR' "$ROOT/.claude/settings.json"; then
    warn "hook commands in settings.json are not anchored to \$CLAUDE_PROJECT_DIR"
    warn "a relative hook path breaks as soon as a session cd's, and stays broken"
  fi
fi

if [[ -n "$(git -C "$ROOT" status --porcelain 2>/dev/null | head -1)" ]]; then
  ok "working tree has uncommitted changes"
fi

branch="$(git -C "$ROOT" branch --show-current 2>/dev/null || true)"
case "$branch" in
  main|master) warn "on '$branch' — branch before doing work you intend to push" ;;
  "") ;;
  *) ok "branch $branch" ;;
esac

echo
exit 0
