---
name: writing-skills
description: How context is organised in this repository — what belongs in CLAUDE.md versus a skill versus a reference, how to write a description that triggers correctly, and the anti-patterns the doctor script checks for. Load before adding or editing anything under .claude/.
---

# Writing context

Context is loaded on every request; a prompt is not. That asymmetry is the whole
design problem. Everything here follows from it.

## Where a thing goes

| Content | Home |
|---|---|
| What the repo is, its few hard constraints, its gotchas | `CLAUDE.md` |
| A procedure or body of knowledge used on *some* tasks | `.claude/skills/<name>/SKILL.md` |
| Detail only needed once you are already doing the task | `.claude/skills/<name>/references/*.md` |
| Scored criteria a critic checks against | `.claude/skills/verification/rubrics/*.md` |
| A specific, repeatable invocation | `.claude/commands/<name>.md` |
| A role with its own tool set and a fresh context | `.claude/agents/<name>.md` |

The test for `CLAUDE.md` is: would this be worth paying for on a request that has
nothing to do with it? Almost nothing passes. Most things are a skill.

## Descriptions are the trigger

A skill's frontmatter `description` is the only part always in context. It is not
a summary — it is a load condition. Write what the task looks like, not what the
file contains.

    description: How to establish a regulatory fact and record it with
      provenance. Load whenever work touches a rulebook, a jurisdiction, or any
      response that states a legal requirement.

"Documentation about rules" would never fire. Name the situations.

## Progressive disclosure

A skill should be readable in a minute. When one grows past that, split the
detail into `references/` and have the SKILL.md say when to open each file. The
goal is that a task loads the paragraph it needs and not the twenty around it.

Depth is cheap; breadth in the always-loaded layer is not.

## Judgement over rules

State a rule when violating it is expensive and the model cannot infer the cost.
Otherwise describe the situation and let judgement operate — an over-specified
rule fires in the cases you did not anticipate, and the model then has to decide
which of your rules you meant.

`references/anti-patterns.md` collects the specific failures worth avoiding,
including the ones that look like diligence.

## Do not restate what a checker enforces

If a command proves a property, point at the command. A paragraph asserting the
same property is weaker evidence, costs context on every request, and goes stale
silently when the check changes.

## Say it once

The same rule in `CLAUDE.md`, a skill, and a command is not three reminders — it
is three things to reconcile, and their wordings will drift. Put it in the layer
that loads when it matters, and reference it from the others.

## Interfaces over examples

When you control a tool, a script, or a file format, spend the effort on making
its shape self-explanatory rather than on examples of using it. An enum with
meaningful values, a required field with an honest name, an error message that
says what to do next — these constrain behaviour without narrowing it. A worked
example teaches one path and quietly discourages the rest.

## Check your work

    scripts/doctor.py            # anti-patterns across the whole context tree
    scripts/doctor.py --strict   # warnings become failures

It reports what it can measure: oversized always-loaded files, missing or
generic descriptions, duplicated rules, directories nothing references, skills
that should have been split. Passing it is not the same as being good, but every
failure it reports is real.
