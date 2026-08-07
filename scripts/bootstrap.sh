#!/usr/bin/env bash
# Turn this template into a real repository.
#
# It fills in the name, offers to drop the parts you are not using, and then
# runs the checks. It deliberately leaves CLAUDE.md's gotchas section empty:
# that section is the highest-value thing in the tree and nobody but you can
# write it.
#
#   scripts/bootstrap.sh "My Project"
#   scripts/bootstrap.sh "My Project" --minimal   # drop channels, crons, decisions

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

NAME="${1:-}"
MINIMAL=0
[[ "${2:-}" == "--minimal" ]] && MINIMAL=1

if [[ -z "$NAME" ]]; then
  echo "usage: scripts/bootstrap.sh \"Project Name\" [--minimal]" >&2
  exit 2
fi

say()  { printf '  %s\n' "$*"; }
step() { printf '\n\033[1m%s\033[0m\n' "$*"; }

step "naming"
# Only the placeholder token, so a project genuinely called <PROJECT> is your problem.
python3 - "$NAME" <<'PY'
import pathlib, sys
name = sys.argv[1]
p = pathlib.Path("CLAUDE.md")
t = p.read_text(encoding="utf-8")
t = t.replace("# <PROJECT>", f"# {name}", 1)
p.write_text(t, encoding="utf-8")
print(f"  CLAUDE.md titled {name!r}")
PY

if [[ "$MINIMAL" -eq 1 ]]; then
  step "removing optional pieces"
  rm -rf .claude/skills/agent-channels .claude/skills/surprise-me decisions cron-registry.json
  python3 - <<'PY'
import pathlib, re
p = pathlib.Path("CLAUDE.md")
t = p.read_text(encoding="utf-8")
t = re.sub(r"^\|\s*`(agent-channels|surprise-me)`.*\n", "", t, flags=re.M)
t = re.sub(r"^\|\s*`decision-register`.*\n", "", t, flags=re.M)
t = re.sub(r"## Decisions\n.*?(?=\n## )", "", t, flags=re.S)
t = re.sub(r"\n{3,}", "\n\n", t)          # removals leave gaps; close them
p.write_text(t, encoding="utf-8")
PY
  rm -rf .claude/skills/decision-register
  say "dropped channels, surprise-me, decisions, crons"
fi

step "hooks"
chmod +x .claude/hooks/*.sh .claude/hooks/*.py scripts/*.sh scripts/*.py 2>/dev/null || true
if bash .claude/hooks/guard-selftest.sh >/dev/null 2>&1; then
  say "guard self-test passes"
else
  say "guard self-test FAILED — run: bash .claude/hooks/guard-selftest.sh"
fi

step "what is left for you"
cat <<'TXT'
  1. CLAUDE.md — the gotchas section. Nobody else can write it, and it is the
     reason the file exists. What would a competent new contributor get wrong
     that they could not have guessed from the file tree?
  2. CLAUDE.md — replace the placeholder constraints, or delete them. Three to
     five, each cheap to state and expensive to violate.
  3. .claude/skills/verification/SKILL.md — put your real check commands in.
  4. .claude/hooks/guard.py — add what THIS repo must never do, and an
     assertion for each in guard-selftest.sh.
TXT

step "checking"
python3 scripts/doctor.py || true
cat <<'TXT'

  A fresh template does not pass. The blocking findings above are your
  checklist; re-run `scripts/doctor.py` until it is clean.
TXT
