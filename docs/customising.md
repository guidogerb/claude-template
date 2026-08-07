# Customising

Order matters. The first two are most of the value; the rest is polish.

## 1. Write the gotchas

The reason `CLAUDE.md` exists. Ask: what would a competent new contributor get
wrong that they could not have guessed by reading the file tree?

Good gotchas are specific and name the failure:

- "This repo owns no database schema — `CREATE TABLE` here is always wrong; the
  migration belongs in `<other repo>`."
- "Two config sources look interchangeable and are not: `X` wins at runtime, `Y`
  only at build time."
- "Generated files under `z/` are overwritten on every build; edit the template."

Bad ones restate what is visible: "this is a TypeScript project", "tests live in
`tests/`". The model can look.

Order by cost of the mistake, not by topic.

## 2. Teach the guard your repository

`DENY_COMMAND` and `PROTECTED_PATHS` in `.claude/hooks/guard.py`. What must never
happen here? Publishing to a package registry, touching production, editing an
applied migration, writing into a vendored directory.

Each rule needs a reason that says what to do instead — the model reads that
string — and an assertion in `guard-selftest.sh`. Add a `must_allow` for the
nearby legitimate case too: a guard that blocks ordinary work gets disabled, and
then nothing is guarded.

## 3. Real check commands

`.claude/skills/verification/SKILL.md` ships with placeholders. Replace them with
what actually runs. Then delete any prose elsewhere that restates what those
commands prove.

## 4. Rubrics when you have repeated yourself

Write one when you have explained the same quality bar twice in review. A rubric
turns taste into something a critic subagent can check, which is the only way it
scales past you.

## 5. Delete

The most underused step. `--minimal` at bootstrap drops channels, crons,
decisions, and `surprise-me`. Anything you keep costs a description in context on
every request, forever.

A tree that only ever grows is the failure this template is arranged to avoid.
Run `/doctor` periodically and treat deletions as progress.

## Keeping it honest in CI

    python3 scripts/doctor.py --strict
    bash .claude/hooks/guard-selftest.sh

Both exit non-zero on failure. Without them the tree drifts, and drift here is
invisible — nothing goes red when a skill stops loading.
