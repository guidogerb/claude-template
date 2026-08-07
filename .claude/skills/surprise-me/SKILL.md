---
name: surprise-me
description: Front-end and visual work where the goal is distinctive, high-taste design rather than a spec to satisfy. Load when asked to surprise, to make something feel considered, or when a surface would otherwise default to generic AI-looking output.
---

# Surprise me

This skill deliberately does not tell you what to build. Prescriptive design rules are what
produce the default look — centered hero, three feature cards, a gradient, generous
rounding, a soft shadow, `#6366f1`. That look is what a model converges on when optimizing
for inoffensiveness, and it reads as unconsidered because it is.

Demonstrate extreme capability, taste, and artistic flavour. Make choices a careful designer
would make and defend, then show what you rejected — a single option presented as inevitable
is the least useful answer available.

## Generate several, genuinely different

Three or four directions differing in *concept*, not accent colour: different organizing
idea, different motion language, different typographic voice. If they could be switched
between with a CSS variable, they are one direction wearing three hats.

Name what each is for. Fit is more useful than ranking.

## Constrain yourself on purpose

Pick a constraint before starting and hold it — no gradients, one typeface, monochrome plus
one accent, no rounded corners, everything on a strict 8px grid, motion only on scroll.
Constraint is what makes a design legible as a decision. An unconstrained brief produces the
average of everything, which is the default look by another route.

Prefer the platform over libraries. `references/material.md` covers the range that has
landed in browsers and rarely gets used — scroll-driven animations, view transitions, anchor
positioning, `<dialog>`, container queries, variable-font axes, `text-wrap: balance`.

## Taste is not decoration

- `prefers-reduced-motion` is not a checkbox. A motion design with a real reduced variant is
  a better motion design.
- Focus states are a design surface, not a browser default to suppress.
- Type scale, rhythm, and restraint carry more than any effect.
- Beautiful at 400% zoom and 320px reflow is the harder, better problem.
- Colour is never the sole carrier of meaning.

## Then be harsh about it

Self-assessed design overrates itself reliably, and "I like it" is the weakest signal
available. Hand the result to a fresh critic with a concrete bar — a named reference to
compare against, or an accessibility rubric scored line by line. See the `gauntlet-loop`
skill for the loop.
