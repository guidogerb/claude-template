---
name: gauntlet-loop
description: Builder/critic fan-out for work that must clear a quality bar rather than merely pass tests. Load when output quality is the deliverable, when a first attempt is "fine" but not good, or when asked to push something until it is genuinely excellent.
---

# The gauntlet loop

A model grading its own output convinces itself the output is good enough. That is the
problem this pattern exists to solve, and it is why a separate evaluator instance
outperforms self-review.

Three parts. All three, or it degrades into a slower version of asking nicely.

**1. Task.** The concrete goal.

**2. Build method.** Decompose into the smallest independently improvable pieces. Fan out
one builder per piece. Give each builder its own **separate** critic — a fresh subagent,
not the builder reflecting.

**3. The bar.** A concrete, inspectable comparison target, not an adjective. "Polished" is
not a bar. A named reference artifact to compare side by side is a bar. A rubric scored
dimension by dimension is a bar. The loop runs until the critic says it clears, so a vague
bar is precisely what makes it stop early.

Set the bar high enough that clearing it is uncertain. A bar the first attempt already meets
turns the whole apparatus into overhead.

## Critic interface

The critic gets the goal, the bar, the applicable rules, and the artifact. It does **not**
get the builder's history, reasoning, or self-assessment — a critic that has read the
justification evaluates the justification. Blind A/B against the reference where possible.
`references/critic-brief.md` is the template.

## Polish, don't originate

Use this on something that already exists and is roughly right. Run from a blank page, the
loop optimizes hard against the bar while drifting off the actual brief — the output is
excellent and wrong, and the drift is hard to see because every piece scored well. Get to a
correct rough version first, then raise it.

## Know what it cannot fix

A harsh critic makes a claim more persuasive, not more true. On anything factual, the loop
improves presentation while leaving accuracy untouched, so pair it with source verification
rather than trusting a confident verdict. Quality bars are for taste and craft; facts need
sources.

## Cost

Long runs — one to two hours is normal — multiplied by the number of pieces. Bound every
subagent with a turn limit, cap the loop at around three rounds per piece, and escalate a
stuck piece instead of quietly lowering the bar. An unreachable bar with no turn limit is
the shape that burns a quota overnight.
