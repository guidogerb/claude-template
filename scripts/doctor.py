#!/usr/bin/env python3
"""Check the context tree for the failures that do not announce themselves.

Context is loaded on every request and never fails loudly: an oversized
CLAUDE.md, a skill whose description never fires, a directory nothing reads —
all of these behave exactly like working configuration. Nothing is red. The only
symptom is that the agent is a bit worse than it should be, forever.

This reports what can be measured. Passing it is not the same as being good,
but every finding is real.

    scripts/doctor.py             report
    scripts/doctor.py --strict    warnings are failures too
    scripts/doctor.py --json      machine-readable
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAUDE_MD = ROOT / "CLAUDE.md"
SKILLS = ROOT / ".claude" / "skills"
AGENTS = ROOT / ".claude" / "agents"
COMMANDS = ROOT / ".claude" / "commands"

# Always-loaded budget. Not a law — a threshold past which someone should have
# to justify the cost. The published guidance is "lightweight, mostly gotchas".
CLAUDE_MD_WORDS = 900
SKILL_WORDS = 700          # past this, split into references/
DESCRIPTION_WORDS = 8      # a description shorter than this cannot say when to load

# Directories Claude Code actually reads. Anything else under .claude/ is inert
# unless something references it.
KNOWN_CLAUDE_DIRS = {"skills", "agents", "commands", "hooks", "plugins"}

BLOCK, WARN = "FAIL", "warn"


@dataclass
class Finding:
    level: str
    code: str
    message: str
    path: str = ""


findings: list[Finding] = []


def add(level: str, code: str, message: str, path: Path | str = "") -> None:
    p = str(Path(path).relative_to(ROOT)) if isinstance(path, Path) else str(path)
    findings.append(Finding(level, code, message, p))


def words(text: str) -> int:
    return len(text.split())


def strip_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw, body = text[3:end], text[end + 4:]
    meta: dict[str, str] = {}
    key = None
    for line in raw.splitlines():
        m = re.match(r"^([a-zA-Z_-]+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            meta[key] = m.group(2).strip()
        elif key and line.startswith((" ", "\t")):
            meta[key] += " " + line.strip()
    return meta, body


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except Exception:
        return ""


# --------------------------------------------------------------------------
# checks


def check_claude_md() -> str:
    if not CLAUDE_MD.exists():
        add(BLOCK, "NO-CLAUDE-MD", "no CLAUDE.md at the project root", CLAUDE_MD)
        return ""
    text = read(CLAUDE_MD)
    # Template comments do not count against the budget; they are meant to go.
    stripped = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    n = words(stripped)
    if n > CLAUDE_MD_WORDS:
        add(WARN, "CLAUDE-MD-SIZE",
            f"{n} words, over the {CLAUDE_MD_WORDS}-word budget. This loads on every "
            f"request. Move task-specific material into a skill.", CLAUDE_MD)

    if "<PROJECT>" in text or "<Constraint>" in text:
        add(BLOCK, "PLACEHOLDER",
            "still contains template placeholders — fill it in or delete the section",
            CLAUDE_MD)

    # Prose that duplicates a mechanical check.
    for pat, msg in [
        (r"(?im)^\s*[-*\d.]*\s*(always|never|must)\b.*\b(format|lint|indent|semicolon|"
         r"trailing whitespace|import order|line length)\b",
         "style rule that a formatter or linter should own"),
        (r"(?i)\brun the tests? (before|after)\b", "restates a workflow the tooling enforces"),
    ]:
        for m in re.finditer(pat, stripped):
            line = stripped[: m.start()].count("\n") + 1
            add(WARN, "DUPLICATES-CHECK", f"line {line}: {msg}", CLAUDE_MD)
            break  # one report per pattern is enough to make the point

    return stripped


def check_unreferenced_dirs(claude_md: str) -> None:
    """The .claude/rules/ trap: real guidance that nothing ever loads."""
    cdir = ROOT / ".claude"
    if not cdir.is_dir():
        return
    referenced = claude_md
    for f in list(SKILLS.rglob("*.md")) + list(AGENTS.glob("*.md")) + list(COMMANDS.glob("*.md")):
        referenced += read(f)
    for sub in sorted(p for p in cdir.iterdir() if p.is_dir()):
        if sub.name in KNOWN_CLAUDE_DIRS:
            continue
        if f".claude/{sub.name}" in referenced or f"{sub.name}/" in referenced:
            continue
        n = sum(1 for _ in sub.rglob("*.md"))
        add(BLOCK, "UNREACHABLE",
            f".claude/{sub.name}/ holds {n} markdown file(s) that nothing loads. "
            f"Claude Code reads {', '.join(sorted(KNOWN_CLAUDE_DIRS))}; anything else "
            f"is inert unless referenced. Move it into a skill or delete it.", sub)


def check_skills() -> list[tuple[Path, dict, str]]:
    out = []
    if not SKILLS.is_dir():
        add(WARN, "NO-SKILLS", "no .claude/skills/ — everything lives in CLAUDE.md", SKILLS)
        return out

    # A flat .md is the other framework's layout and will not be picked up here.
    for stray in SKILLS.glob("*.md"):
        add(BLOCK, "FLAT-SKILL",
            "skills are directories: .claude/skills/<name>/SKILL.md, not a flat file",
            stray)

    for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        skill = d / "SKILL.md"
        if not skill.exists():
            add(BLOCK, "NO-SKILL-MD", f"{d.name}/ has no SKILL.md", d)
            continue
        meta, body = strip_frontmatter(read(skill))
        out.append((skill, meta, body))

        if not meta.get("name"):
            add(BLOCK, "NO-NAME", "frontmatter has no `name`", skill)
        elif meta["name"] != d.name:
            add(WARN, "NAME-MISMATCH",
                f"frontmatter name `{meta['name']}` does not match the directory `{d.name}`",
                skill)

        desc = meta.get("description", "")
        if not desc:
            add(BLOCK, "NO-DESCRIPTION",
                "frontmatter has no `description` — this is the only part always in "
                "context, and without it the skill never loads", skill)
        else:
            if words(desc) < DESCRIPTION_WORDS:
                add(WARN, "THIN-DESCRIPTION",
                    f"description is {words(desc)} words. It is a load condition, not a "
                    f"title: say when to use this.", skill)
            if not re.search(r"(?i)\b(load|use|when|before|after|whenever)\b", desc):
                add(WARN, "NO-TRIGGER",
                    "description does not say when to load it — name the situations", skill)

        n = words(body)
        refs = list((d / "references").glob("*.md")) + list((d / "rubrics").glob("*.md"))
        if n > SKILL_WORDS and not refs:
            add(WARN, "SKILL-SIZE",
                f"{n} words with no references/ — split the detail out so a task loads "
                f"the part it needs", skill)
    return out


def check_index(claude_md: str, skills: list[tuple[Path, dict, str]]) -> None:
    """An index pointing at nothing teaches the reader to ignore the index."""
    names = {m.get("name") or p.parent.name for p, m, _ in skills}
    for name in sorted(names):
        if name not in claude_md:
            add(WARN, "UNINDEXED",
                f"skill `{name}` is not mentioned in CLAUDE.md; it will only load if the "
                f"description happens to match", SKILLS / name / "SKILL.md")
    for m in re.finditer(r"^\|\s*`([a-z0-9-]+)`\s*\|", claude_md, re.M):
        if m.group(1) not in names:
            add(BLOCK, "PHANTOM-SKILL",
                f"CLAUDE.md indexes `{m.group(1)}`, which does not exist", CLAUDE_MD)


def check_contradictions(claude_md: str, skills) -> None:
    """Conflicting instructions cost more than silence."""
    corpus = [("CLAUDE.md", claude_md)] + [(str(p.parent.name), b) for p, _, b in skills]
    pairs = [
        (r"(?i)never (write|add) comments", r"(?i)(document|comment) (all|every|complex)"),
        (r"(?i)\b(be concise|keep it short)\b", r"(?i)\b(thorough|comprehensive|detailed)\s+(explanation|answer)"),
        (r"(?i)do not (create|write) .*(docs|documentation|files)", r"(?i)(always|must) (create|write) .*(docs|documentation)"),
    ]
    for a, b in pairs:
        hits = [n for n, t in corpus if re.search(a, t)]
        anti = [n for n, t in corpus if re.search(b, t)]
        if hits and anti:
            add(WARN, "CONTRADICTION",
                f"conflicting guidance between {', '.join(hits)} and {', '.join(anti)} — "
                f"the model must reconcile these before it can act")


def check_agents_and_commands() -> None:
    for f in sorted(AGENTS.glob("*.md")) if AGENTS.is_dir() else []:
        meta, body = strip_frontmatter(read(f))
        for key in ("name", "description"):
            if not meta.get(key):
                add(BLOCK, "AGENT-FRONTMATTER", f"agent has no `{key}`", f)
        if meta.get("tools") and "Write" in meta["tools"] and "review" in meta.get("description", "").lower():
            add(WARN, "REVIEWER-CAN-WRITE",
                "a reviewing agent has Write access; a critic that can edit stops being "
                "an independent check", f)
    for f in sorted(COMMANDS.glob("*.md")) if COMMANDS.is_dir() else []:
        meta, _ = strip_frontmatter(read(f))
        if not meta.get("description"):
            add(WARN, "COMMAND-FRONTMATTER", "command has no `description`", f)


def check_hooks() -> None:
    settings = ROOT / ".claude" / "settings.json"
    if not settings.exists():
        return
    try:
        data = json.loads(read(settings))
    except Exception as e:  # noqa: BLE001
        add(BLOCK, "SETTINGS-PARSE", f"settings.json does not parse: {e}", settings)
        return

    for event, entries in (data.get("hooks") or {}).items():
        for entry in entries:
            for hook in entry.get("hooks", []):
                cmd = hook.get("command", "")
                if not cmd:
                    continue
                if "CLAUDE_PROJECT_DIR" not in cmd:
                    add(BLOCK, "UNANCHORED-HOOK",
                        f"{event} hook is not anchored to $CLAUDE_PROJECT_DIR: {cmd!r}. "
                        f"Claude Code does not chdir before firing hooks and the Bash cwd "
                        f"persists, so a relative path breaks on the first cd — and a hook "
                        f"that cannot run exits non-2, which is NOT blocking. It fails open.",
                        settings)

    # A deny rule containing a shell operator may never match: commands are
    # decomposed before matching.
    for rule in (data.get("permissions") or {}).get("deny", []):
        if re.search(r"[|;&]|\$\(", rule):
            add(WARN, "UNMATCHABLE-DENY",
                f"deny rule {rule!r} contains a shell operator. Commands are split on "
                f"those before matching, so this may never fire — enforce it in the "
                f"PreToolUse guard, which sees the raw command.", settings)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args()

    claude_md = check_claude_md()
    skills = check_skills()
    check_unreferenced_dirs(claude_md)
    check_index(claude_md, skills)
    check_contradictions(claude_md, skills)
    check_agents_and_commands()
    check_hooks()

    blocking = [f for f in findings if f.level == BLOCK]
    warnings = [f for f in findings if f.level == WARN]

    if a.json:
        print(json.dumps({"findings": [asdict(f) for f in findings],
                          "blocking": len(blocking), "warnings": len(warnings)}, indent=2))
    else:
        if not findings:
            print("\n  no findings\n")
        else:
            print()
            for f in findings:
                colour = "\033[31m" if f.level == BLOCK else "\033[33m"
                loc = f"  {f.path}" if f.path else ""
                print(f"  {colour}[{f.level}]\033[0m {f.code}{loc}")
                for line in _wrap(f.message):
                    print(f"         {line}")
            print()
        print(f"  {len(skills)} skill(s), {len(blocking)} blocking, {len(warnings)} warning(s)")

    if blocking or (a.strict and warnings):
        return 1
    return 0


def _wrap(text: str, width: int = 78) -> list[str]:
    out, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > width:
            out.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        out.append(line)
    return out


if __name__ == "__main__":
    sys.exit(main())
