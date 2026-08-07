#!/usr/bin/env bash
# Scaffold an isolated agent workspace for a channel-connected agent.
#
# Mechanism from the ClaudeClaw blueprint by Jay / RoboLabs (CC BY 4.0):
# https://github.com/robonuggets/claudeclaw
#
# It creates the directories and asserts the three isolation rules that fail
# SILENTLY — shared state dir, shell env vars that never reach the subprocess,
# and a channel entry in .mcp.json. It never writes a bot token: a script that
# writes secrets is a script that eventually logs them.
#
#   scripts/scaffold-agent.sh alpha            create agents/alpha
#   scripts/scaffold-agent.sh --check alpha    verify isolation only
#   scripts/scaffold-agent.sh --check          verify every agent found

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHECK_ONLY=0
FRESH=0
PLATFORM="${CLAW_PLATFORM:-telegram}"

usage() { sed -n '3,14p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check) CHECK_ONLY=1; shift ;;
    --platform) PLATFORM="$2"; shift 2 ;;
    -h|--help) usage 0 ;;
    -*) echo "unknown flag: $1" >&2; usage 2 ;;
    *) AGENT="$1"; shift ;;
  esac
done

case "$PLATFORM" in
  telegram|discord) ;;
  *) echo "platform must be telegram or discord, got: $PLATFORM" >&2; exit 2 ;;
esac

STATE_VAR="$(echo "$PLATFORM" | tr '[:lower:]' '[:upper:]')_STATE_DIR"

fail=0
note() { printf '  %s\n' "$*"; }
ok()   { printf '  \033[32m[ ok ]\033[0m %s\n' "$*"; }
bad()  { printf '  \033[31m[FAIL]\033[0m %s\n' "$*"; fail=1; }
warn() { printf '  \033[33m[warn]\033[0m %s\n' "$*"; }

# ---------------------------------------------------------------- checks

check_agent() {
  local dir="$1" name
  name="$(basename "$dir")"
  printf '\n%s\n' "$name"

  # 1. Its own state dir, named absolutely, or every agent shares one token.
  local settings="$dir/.claude/settings.local.json"
  if [[ ! -f "$settings" ]]; then
    bad "no .claude/settings.local.json — env vars set in the shell do not reach the MCP subprocess"
  elif ! grep -q "\"$STATE_VAR\"" "$settings"; then
    bad "settings.local.json does not set $STATE_VAR — agents will share a bot token"
  elif ! grep -q "\"$STATE_VAR\"[[:space:]]*:[[:space:]]*\"/" "$settings"; then
    bad "$STATE_VAR is not an absolute path"
  else
    ok "$STATE_VAR set to an absolute path"
  fi

  # 2. An .mcp.json with a channel entry means two processes polling one bot.
  local mcp="$dir/.mcp.json"
  if [[ ! -f "$mcp" ]]; then
    bad "no .mcp.json — it must exist and be empty"
  elif grep -qi "telegram\|discord" "$mcp"; then
    bad ".mcp.json names a channel — duplicate processes will poll the same bot"
  else
    ok ".mcp.json carries no channel entry"
  fi

  # 3. An allow list must exist before the bot is ever live.
  local access="$dir/.claude/$PLATFORM/access.json"
  if [[ ! -f "$access" ]]; then
    bad "no $PLATFORM/access.json — write the allow list BEFORE first launch, not after"
  elif ! grep -q '[0-9]' "$access"; then
    # Empty is the correct state for a workspace that was just created, and a
    # blocking one for a workspace about to be launched. Same file, different
    # question, so the severity follows the mode rather than the contents.
    if [[ "$FRESH" -eq 1 ]]; then
      warn "access list is empty — fill it in before first launch"
    else
      bad "access.json names nobody: a live bot with an empty allow list is a public remote"
    fi
  else
    ok "access list present"
  fi

  # A token in a tracked file is the failure this repo cannot take back.
  if git -C "$ROOT" ls-files --error-unmatch "$settings" >/dev/null 2>&1; then
    bad "settings.local.json is TRACKED BY GIT — it holds the bot token, and this repo is public"
  fi
}

# ---------------------------------------------------------------- scaffold

if [[ "$CHECK_ONLY" -eq 0 ]]; then
  [[ -n "${AGENT:-}" ]] || { echo "name the agent, e.g. scaffold.sh alpha" >&2; usage 2; }
  dir="$ROOT/agents/$AGENT"
  [[ -e "$dir" ]] && { echo "$dir already exists; refusing to overwrite" >&2; exit 1; }

  mkdir -p "$dir/.claude/$PLATFORM" "$dir/memory"
  printf '{\n  "mcpServers": {}\n}\n' > "$dir/.mcp.json"
  cat > "$dir/.claude/settings.local.json" <<JSON
{
  "env": {
    "${STATE_VAR}": "${dir}/.claude/${PLATFORM}",
    "$(echo "$PLATFORM" | tr '[:lower:]' '[:upper:]')_BOT_TOKEN": "PASTE_TOKEN_HERE"
  }
}
JSON
  printf '{\n  "allowed": []\n}\n' > "$dir/.claude/$PLATFORM/access.json"
  cat > "$dir/cron-registry.json" <<JSON
{
  "description": "Crons for the ${AGENT} agent. Recreated on session startup. Ships empty.",
  "schema_version": 1,
  "crons": []
}
JSON
  cat > "$dir/CLAUDE.md" <<MD
# ${AGENT}

Agent workspace. The repository root CLAUDE.md still applies — this file adds only what
is specific to this agent.

## Session Startup

Read \`cron-registry.json\` and recreate every enabled cron with CronCreate.

## Scope

State what this agent is for, and what it must hand back. Agents cannot message each
other; the operator is the router.

## Channel conduct

A chat message is an export path: anything this agent can read, it can now relay
off this machine. Anything uncertain says so in the message itself, not in a
document the reader could go find.
MD
  touch "$dir/memory/.gitkeep"

  echo "created agents/$AGENT"
  note "paste the bot token into $dir/.claude/settings.local.json"
  note "add your user id to $dir/.claude/$PLATFORM/access.json BEFORE first launch"
  FRESH=1
  AGENTS=("$dir")
else
  if [[ -n "${AGENT:-}" ]]; then
    AGENTS=("$ROOT/agents/$AGENT")
  else
    shopt -s nullglob
    AGENTS=("$ROOT"/agents/*/)
    shopt -u nullglob
    [[ ${#AGENTS[@]} -gt 0 ]] || { echo "no agents/ workspaces found"; exit 0; }
  fi
fi

echo
echo "isolation checks (${PLATFORM})"
for a in "${AGENTS[@]}"; do check_agent "${a%/}"; done

echo
if [[ "$fail" -ne 0 ]]; then
  echo "FAIL — do not launch until the findings above are cleared."
  echo "       These fail silently at runtime: shared tokens make two agents"
  echo "       answer as each other, and an empty allow list is a public remote."
  exit 1
fi
if [[ "$FRESH" -eq 1 ]]; then
  echo "PASS — isolation is in place. Add the token and the allow list, then re-run --check."
else
  echo "PASS"
fi
