# <PROJECT>

<!--
This file is loaded into EVERY session. Everything here is context you pay for
on every request, whether or not it is relevant.

Keep it to four things:
  1. What this repo is, in two or three sentences.
  2. The handful of constraints that are not judgement calls.
  3. Gotchas — what you cannot infer from the file tree, ordered by cost.
  4. Pointers to skills, which load on demand.

What does NOT belong here:
  - Anything visible from `ls` or a package manifest. The model can look.
  - Anything a linter, type checker, or test suite already enforces. Point at
    the command instead; a passing check is stronger evidence than a paragraph.
  - Style rules the surrounding code already demonstrates.
  - The same rule stated twice in different words. Conflicting restatements
    cost more than silence, because they have to be reconciled before acting.

Run `scripts/doctor.py` to check this file and the skills tree against those
rules. Delete these comments once you have filled it in.
-->

One or two sentences: what this project is and who it serves. Then where the
authoritative material lives — a spec directory, an API contract, a schema — and
the single entrypoint for common operations, if there is one.

## Constraints that are not judgement calls

<!--
Three to five, maximum. Each one should be cheap to state and expensive to
violate. If a rule is merely a preference, delete it and let judgement operate:
newer models read surrounding context well, and an over-specified rule fires in
the cases you did not anticipate.

Anything mechanically enforced belongs in the line below this list, not in it.
-->

1. **<Constraint>.** Why it exists, in one sentence, and what the failure looks
   like if it is violated.
2. **<Constraint>.**
3. **<Constraint>.**

`<your check command>` enforces the rest mechanically. Run it rather than
reasoning about whether you complied.

## Gotchas

<!--
The highest-value section. Order by how expensive the mistake is, not by topic.
Good gotchas are non-obvious, specific, and name the failure mode:

  - "This repo owns no database schema — writing CREATE TABLE here is always
    wrong; migrations belong in <other repo>."
  - "Two config sources look interchangeable and are not: X wins at runtime, Y
    only at build time."
  - "Generated files under z/ are overwritten on every build; edit the template."

Bad gotchas restate the obvious: "this is a TypeScript project", "tests are in
tests/".
-->

- **<The most expensive mistake available in this codebase.>**
- **<The second.>**
- <Smaller sharp edges.>

## Skills

<!-- Only list skills that exist. An index pointing at nothing trains the reader
     to ignore the index. -->

| Skill | Load when |
|---|---|
| `verification` | reviewing your own work before handoff |
| `gauntlet-loop` | output quality is the deliverable and self-review is too soft |
| `writing-skills` | adding to or editing this context tree |
| `decision-register` | an open question is blocking work |
| `surprise-me` | design work that would otherwise default to generic |
| `agent-channels` | Telegram/Discord, agent workspaces, scheduled prompts |

## Decisions

<!--
Delete this section if you are not using the register. If you keep it, state
the standing authority plainly: what the agent may decide alone, and what it
must escalate. An agent that has to ask about everything is slow; one that
decides everything is dangerous. The line is usually reversibility.
-->

Choose the conservative default — the reversible direction — record it in
`decisions/register.toml`, state the assumption, and proceed. Ask only when the
question is one of scope, where a wrong assumption wastes days rather than
minutes.

This covers choosing between options. It never covers asserting a fact about the
world. A question that would be resolved by stating a version, a URL, a price,
or a legal requirement is not a default — it is a fabrication, and it stays open.

## Autonomous mode

<!-- Delete if you never run unattended. -->

The deny list in `.claude/settings.json` and the PreToolUse guard at
`.claude/hooks/guard.py` are the only barriers when permission prompts are off.
Treat a block as correct information about scope: do not rephrase the command to
get past it, and do not disable the hook. If a block looks wrong, stop and say so.

`docs/hooks.md` explains why a broken hook fails *open* and silent, and how the
preflight catches it.
