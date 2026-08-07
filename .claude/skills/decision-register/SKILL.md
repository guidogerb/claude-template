---
name: decision-register
description: The open-question register — how to tell a blocker from a default, what a conservative default is, and which questions are never defaulted. Load before starting a deliverable, or when an unanswered question appears mid-task.
---

# The decision register

`decisions/register.toml` is the live state; `decisions/resolved.toml` is the
record. The point is narrow: give an agent somewhere to put an open question that
is neither "stop and wait" nor "guess and continue".

## Two kinds of open question

A question **with a default** is not a blocker. Take the default, say in your
output that you took it, and keep going.

A question **without one** is a hard blocker. Stop and report it. These are
usually legal, financial, or dependent on something outside this repository —
places where a plausible guess produces confident work built on a false premise.
That is expensive to unwind and hard to notice, because everything downstream
looks fine.

## What makes a default conservative

The **reversible** direction: the one that preserves options, where being wrong
costs rework rather than an unwindable commitment. When two options are equally
reversible, prefer the one that is easier to explain afterwards.

Reversibility is the whole test. It is why a decision record has to state it.

## What is never defaulted

Anything that would be resolved by **asserting a fact about the world** — a
version, a price, a limit, a legal requirement, a URL. That is not a default, it
is a fabrication, and no amount of standing authority converts one into the
other. Leave it open and name what someone would need to look up.

Also never defaulted: turning on something that is off for a safety reason.
There, "don't" is the conservative direction, so a default toward "do" is not
conservative at all — it is the change wearing a default's clothes.

## Defaults do not discharge obligations

Accepting a default unblocks the work, not the task behind it. Whatever a human
still owes stays owed, and surfacing that list in session summaries is what keeps
the register from becoming a quiet pile of things nobody will do.

## Do not carry the state in your head

Read the register rather than working from a remembered list. A stale blocker
list is worse than none: it invites working around something resolved last week,
or ignoring something added yesterday. Read the recorded answer too — many
accepted defaults are deliberately narrow, and unblock less than their title
suggests.
