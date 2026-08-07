# Context engineering

The principles this template is built on, and where they come from.

The source is Anthropic's [The new rules of context engineering for Claude 5
generation models](https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models)
by Thariq Shihipar, which reports removing over 80% of Claude Code's system
prompt with no measurable loss on coding evaluations. The rest is what fell out
of applying it to real repositories.

## The asymmetry

A prompt is written for one task. Context is paid for on every request, whether
or not it is relevant. That is the entire design problem, and every rule below is
a consequence of it.

Context also never fails loudly. An oversized `CLAUDE.md`, a skill whose
description never fires, a directory nothing reads — all behave exactly like
working configuration. Nothing turns red. The only symptom is that the agent is
slightly worse than it should be, indefinitely. `scripts/doctor.py` exists
because that class of failure needs a check.

## Judgement over rules

Guardrails were once necessary because the model would otherwise get it wrong at
scale. Newer models read surrounding context well enough that a blanket rule now
fires mostly in the cases you did not anticipate.

> Then: *In code, default to writing no comments. Never write multi-paragraph
> docstrings.*
> Now: *Write code that reads like the surrounding code: match its comment
> density, naming, and idiom.*

Keep a hard rule where violating it is expensive and the cost is not visible from
the code. Everything else is a situation to describe, not a law to legislate.

## Progressive disclosure

Load the right context at the right time. `CLAUDE.md` carries what is true for
every request; skills carry what is true for some; `references/` carries what you
only need once you are already doing the task.

The failure this replaces is the central repository of everything anyone might
need, built on the assumption that the model will not find it otherwise. It will
— given a description that says when to look.

## Descriptions are load conditions

A skill's frontmatter `description` is the only part always in context. Write it
as a trigger — the situations that should cause it to load — rather than a
summary of the file. This is the single highest-leverage line in a skill.

## Say it once

The same rule in three files is not emphasis. It is three things to reconcile,
and their wordings drift until they conflict. A model reading contradictory
instructions spends reasoning deciding which you meant before it can start.

Put a rule in the layer that loads when it matters. Reference it elsewhere.

## Interfaces, not examples

Examples constrain the exploration space: the model reproduces the shape it was
shown. Where you own the tool, spend the effort on making its shape
self-explanatory — meaningful enum values, honest field names, error messages
that say what to do next.

A `status` field with `pending | in_progress | completed` communicates the
workflow without a single example of using it.

## Point at checks, do not restate them

A linter passing is stronger evidence than a paragraph claiming the property, and
it cannot go stale silently. In this template, `CLAUDE.md` names the check
command instead of listing what the check enforces.

Corollary: **read the results, not the exit code.** A suite that ran zero tests,
a linter with no files, and a build with nothing to build all exit `0`. Anything
that can only ever skip is indistinguishable from something broken.

## Rich references

A spec can be a test suite. A design can be an HTML mockup. A quality bar can be
a rubric a critic scores against. Prefer artifacts in a form the model already
reads precisely — code and structured files beat prose descriptions of code.

That is what `.claude/skills/verification/rubrics/` is for, and why the
`gauntlet-loop` skill hands a critic a rubric rather than an adjective.

## Memory is not a file you maintain

Durable facts about the user and the work are stored by the agent now. Keep
`CLAUDE.md` for what is true about the *repository*, and let session memory carry
what is true about the person.

## What this template adds

Applying the above to real repositories turned up failures the article does not
cover, mostly around things that fail silently:

- `.claude/rules/` and similar directories are inert unless referenced. Real
  guidance, never loaded, and the team stops repeating it in review because they
  believe it is in force.
- Hooks fail open — see `docs/hooks.md`.
- Deny rules containing shell operators may never match.
- "Absent" rendered as "zero" is a lie the reader cannot detect.

Each of these is a check in `scripts/doctor.py`, because a principle nobody can
verify is a principle that erodes.
