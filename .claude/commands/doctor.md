---
description: Check the context tree for anti-patterns and rightsize it
---

Run `scripts/doctor.py` and work the findings.

Then read `CLAUDE.md` and each `SKILL.md` with the `writing-skills` skill loaded
and judge what the script cannot measure:

- Is anything here that the model could see by looking at the repository?
- Is anything here that a linter, type checker, or test already enforces?
- Does any rule fire in cases nobody intended?
- Would a skill's description actually cause it to load for the task it is for?

Propose deletions explicitly, with a reason each. Deleting context is the point
of this command — a tree that only ever grows is the failure it exists to catch.
