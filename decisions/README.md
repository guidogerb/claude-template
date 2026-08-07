# Decisions

`register.toml` holds open questions. `resolved.toml` is the record of answered
ones — append, never edit in place, or the register becomes a snapshot of what
someone currently believes rather than a history of what was decided.

Two rules make this useful rather than ceremonial:

**A default means work continues.** An entry with a `default` is not a blocker.
The agent takes it, says so in its output, and proceeds. Entries without one stop
the work, which is why every entry needs a deliberate answer to "is there a safe
default here?".

**A default is never a fact.** If the question would be settled by looking
something up, it is not defaultable at any confidence.

See the `decision-register` skill.
