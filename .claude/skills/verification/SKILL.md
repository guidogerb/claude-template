---
name: verification
description: How to check your own work before handing it off — what the mechanical checks already prove, what only judgement can catch, and the rubrics a critic scores against. Load before completing a deliverable, opening a PR, or reviewing a working tree.
---

# Verifying work

## Run the checks first

<!-- Replace with this repository's actual commands. Keep the list short and
     keep it accurate: a command that no longer exists teaches the reader to
     stop trusting the list. -->

    <lint command>
    <type check>
    <test command>
    <build>

Whatever these prove, do not re-argue in prose. "I reviewed the imports and they
look correct" is weaker evidence than the linter passing, and it costs more.

**Read the results, not the exit code.** A suite that ran zero tests, a linter
with no files to check, and a build with nothing to build all exit `0`. A stage
that can only ever skip is indistinguishable from one that is broken — and it
stays that way for months, because nothing is red.

## What the checks cannot see

This is what review is for, and it is worth naming explicitly because it is easy
to feel finished when the pipeline is green:

- Does the code do what the task asked, as opposed to what it says it does?
- Is a cited source real, and does it say what the citation claims?
- Does an error path leave the system in a state someone can recover from?
- Does this belong to the current task, or has it quietly grown into the next one?
- Would a competent reviewer who did not write it understand why it is shaped
  this way?
- What did you change that nobody asked for?

## Rubrics

`rubrics/` holds scored criteria so a critic can check taste, not just compliance:

- `rubrics/code-change.md` — any diff
- `rubrics/decision-record.md` — a decision worth writing down
- `rubrics/research-claim.md` — anything asserted as fact

Add rubrics for the artifacts this repo actually produces. A rubric is worth
writing when you have twice explained the same quality bar in review.

## Use a separate critic

Self-review in the same context is the weakest form of verification available:
the reasoning that produced the work also justifies it. Spawn a subagent with the
rubric and the artifact — and without your explanation of why you did it that
way. See the `gauntlet-loop` skill.

## Reporting

File and line. Only real findings. A review listing two defects and six
restatements of the rules is worse than one listing two defects, because the
reader has to sort them.

If you found nothing, say so plainly. Padding a review to look thorough teaches
people to skim your reviews.
