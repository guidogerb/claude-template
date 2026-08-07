# Anti-patterns

Ordered by how much they cost. The first three all look like diligence, which is
what makes them durable.

## The unreachable tree

A directory of carefully written guidance that nothing loads. `.claude/rules/`
is the classic — it is not a directory Claude Code reads, so unless `CLAUDE.md`
references it, every word is inert. This is worse than having nothing, because
the team believes the guidance is in force and stops repeating it in review.

Anything under `.claude/` other than `skills/`, `agents/`, `commands/`, `hooks/`,
and `settings*.json` is loaded only if something points at it. `doctor.py`
flags unreferenced directories.

## The kitchen-sink CLAUDE.md

Everything anyone might need, in the file that loads every time. It grows because
each addition is individually defensible. Symptoms: sections about how to run
tests, restatements of the linter's rules, a directory listing, style guidance
the code already demonstrates.

Ask of each line: is this worth paying for on a request that has nothing to do
with it?

## Three copies of one rule

The same constraint in `CLAUDE.md`, a skill, and a command. Nobody updates all
three, so they drift, and then they conflict. A model reading contradictory
instructions has to spend reasoning deciding which you meant before it can start
the actual task.

## Rules the model cannot follow and cannot ignore

"Never write comments" beside "document complex logic". "Be concise" beside a
demand for thorough explanations. Each was written for a real failure; together
they are noise. Prefer one situational statement: *match the comment density of
the surrounding code.*

## Prose that duplicates a check

    ❌  All source files must include the licence header.
    ✅  `make check` enforces headers, licences, and import order.

The check is stronger evidence and cannot go stale silently.

## Descriptions that describe the file

    ❌  description: Notes about our deployment process.
    ✅  description: How to deploy, roll back, and verify a release. Load before
        any deploy, or when a release needs backing out.

The first never fires. A description is a load condition.

## The skill that is a manual

Forty pages under one SKILL.md. It either burns context or gets skimmed. Split
into `references/` and say when to open each part.

## Examples where an interface belongs

Five worked examples of calling a tool, when renaming two parameters would have
made it obvious. Examples also narrow the space: the model reproduces the shape
it was shown and stops considering the others.

## Stale specifics

Version pins, file counts, "currently blocked by X", lists of open items. These
rot, and a confidently wrong specific is worse than a pointer. Point at the
command that reports the current state.

## Absent rendered as zero

A report that shows `0` when it means "could not measure". The two are different
claims, and only one is a statement about the world. This is a documentation
failure as much as a code one — say unknown.

## Optimising for the demo

A skill written so the agent produces impressive output on the first try, rather
than correct output on the hundredth. Usually shows up as instructions to be
confident, thorough, or comprehensive. None of those are properties of the work.
