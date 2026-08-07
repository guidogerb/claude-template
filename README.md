# claude-code-template

A base repository for agentic projects using Claude Code. It ships a context tree
built for progressive disclosure, a PreToolUse guard that fails **closed**, a
linter for the context tree itself, and rubric-driven critics.

    git clone <this> my-project && cd my-project && rm -rf .git && git init
    scripts/bootstrap.sh "My Project"        # or: --minimal
    scripts/doctor.py                        # your remaining checklist

A fresh copy deliberately does not pass `doctor.py`. The blocking findings are
the parts only you can write.

## What is here

```
CLAUDE.md                  always loaded — repo, hard constraints, gotchas, index
.claude/
  settings.json            deny list + anchored hooks
  hooks/
    guard.py               PreToolUse barrier; exits 2 to block
    guard-selftest.sh      35 assertions, including the fail-open cases
    preflight.sh           SessionStart: is the guard actually guarding?
  skills/                  loaded on demand, by description
    writing-skills/          how to add to this tree — read this first
    verification/            what to check, plus rubrics/ for critics
    gauntlet-loop/           builder/critic fan-out against a concrete bar
    decision-register/       blockers vs defaults
    surprise-me/             design work that would otherwise look generic
    agent-channels/          Telegram/Discord, isolation, crons
  agents/
    critic.md                scores against a rubric; read-only
    researcher.md            facts with provenance
  commands/
    doctor.md, verify.md
scripts/
  bootstrap.sh             turn the template into your repo
  doctor.py                lint the context tree
  scaffold-agent.sh        isolated agent workspace + isolation checks
decisions/                 open questions, with defaults
cron-registry.json         durable scheduled prompts, all disabled
docs/
  context-engineering.md   the principles and where they come from
  hooks.md                 why a broken hook fails open
```

## The two ideas worth knowing before you edit anything

**Context is paid for on every request.** `CLAUDE.md` is the only always-loaded
file, so it holds what is true for every task: what the repo is, the few
constraints that are not judgement calls, and the gotchas nobody could infer from
the file tree. Everything else is a skill that loads when its description
matches. `docs/context-engineering.md` explains why.

**Context never fails loudly.** A skill whose description never fires, a
directory nothing reads, a hook that silently stopped running — all look exactly
like working configuration. That is what `scripts/doctor.py` is for.

## scripts/doctor.py

Checks what can be measured:

| Finding | Why it matters |
|---|---|
| `UNREACHABLE` | a `.claude/` directory nothing loads — real guidance, inert |
| `UNANCHORED-HOOK` | a relative hook path breaks on the first `cd`, and fails open |
| `UNMATCHABLE-DENY` | a deny rule with a pipe may never match anything |
| `NO-DESCRIPTION` / `NO-TRIGGER` | a skill that will not load when it should |
| `PHANTOM-SKILL` | the index points at something that does not exist |
| `CONTRADICTION` | conflicting instructions the model must reconcile first |
| `CLAUDE-MD-SIZE` | always-loaded budget exceeded |
| `DUPLICATES-CHECK` | prose asserting what a linter already proves |
| `FLAT-SKILL` | `skills/x.md` instead of `skills/x/SKILL.md` — never loads |

Run it in CI with `--strict`. Passing is not the same as being good, but every
finding is real.

## The guard

`.claude/hooks/guard.py` is the barrier when permission prompts are off. It sees
the **raw, undecomposed** command, which is what lets it catch things a
`permissions.deny` pattern provably cannot — Claude Code splits commands on shell
operators before matching, so a deny rule containing a pipe may never fire.

It fails closed: an internal exception or unparseable input exits `2`. This
matters more than it sounds, because **any exit code other than 2 is treated as
non-blocking**. A guard that crashes, or whose path cannot be resolved, does not
announce itself — it just stops guarding. `docs/hooks.md` covers all three of the
hook system's silent failure modes.

    bash .claude/hooks/guard-selftest.sh     # 35 assertions, incl. foreign-cwd

Add a rule and an assertion together, or the file rots.

## Customising

Work in this order. The first two are where the value is.

1. **Gotchas in `CLAUDE.md`.** What would a competent new contributor get wrong
   that they could not have guessed from the file tree? Order by cost of the
   mistake. This is the highest-value writing in the repo and nobody else can do
   it.
2. **`guard.py`** — what must this repo never do? One assertion per rule.
3. **`verification/SKILL.md`** — your real check commands.
4. **Rubrics** — add one when you have twice explained the same quality bar in
   review.
5. **Delete what you are not using.** `--minimal` drops channels, crons,
   decisions, and `surprise-me`. An unused skill is not free: its description sits
   in context on every request.

## Attribution

The context-engineering principles follow Anthropic's [The new rules of context
engineering for Claude 5 generation
models](https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models)
by Thariq Shihipar.

`agent-channels` and `scaffold-agent.sh` follow the [ClaudeClaw
blueprint](https://github.com/robonuggets/claudeclaw) by Jay / RoboLabs, licensed
CC BY 4.0. The blueprint itself is not vendored here — the skill links to it.

`gauntlet-loop` follows the technique described by Matt Shumer and popularised by
Jay E / RoboNuggets.
