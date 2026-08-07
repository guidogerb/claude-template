# Critic brief template

What the critic receives. Withholding the builder's reasoning is deliberate — include only
these four sections.

    GOAL
      <what this piece is for, in one or two sentences>

    BAR
      <the rubric path, or the named reference artifact to compare against>
      Score every dimension. Any `fail` means it does not clear.

    RULES
      <the constraints that bound the piece — e.g. zero third-party runtime JS,
       DOM never canvas, WCAG 2.2 AA, §2.5 provenance>

    ARTIFACT
      <the file paths, or the rendered output>

    Return: per-dimension score, the specific defects with file and line, and a single
    verdict — clears / does not clear. Do not rewrite the artifact. Do not soften a
    finding because the constraint was hard to satisfy.

## What not to include

- The builder's explanation of its choices. The critic would evaluate the explanation.
- The number of previous iterations. It invites "good enough by now".
- The builder's own self-assessment.

## Blind comparison

Where a reference artifact exists, present both without labelling which is the candidate.
A critic that knows which one is ours grades ours more kindly.

## Loop termination

The loop ends when the critic clears the artifact, not when the builder believes it is
done. Cap iterations anyway — three rounds without the verdict moving means the bar is
mis-specified or the piece is decomposed wrong, and a fourth round will not discover that.

Escalate a stuck piece rather than lowering the bar. Lowering it silently is how a gauntlet
loop produces a confident verdict about nothing.
