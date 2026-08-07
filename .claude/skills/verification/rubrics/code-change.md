# Rubric: code change

Score each dimension pass / weak / fail. Any `fail` blocks. Cite file and line.

## 1. Does what was asked

The diff addresses the stated task, and the reviewer can tell that without being
told. **Fail:** scope that nobody requested, bundled in "while I was there".

## 2. Reads like its neighbours

Comment density, naming, error handling, and idiom match the surrounding code.
A file that announces a different author has a cost even when it is better.

## 3. Failure paths exist and are honest

Errors are handled or deliberately propagated — not swallowed, not logged and
continued past. Messages say what to do next. **Fail:** a bare catch that hides
a condition the caller needed.

## 4. Unknown is not zero

Anything reporting a count, a status, or a measurement distinguishes "measured
none" from "could not measure". **Fail:** a default that silently asserts a fact.

## 5. Tested where testing is possible

New behaviour has a test that would fail without the change. **Weak:** a test
that only asserts the code ran. **Fail:** a test whose assertions cannot fail.

## 6. No new always-on cost

No new dependency, background job, network call, or startup work that the task
did not require. If there is one, it is named in the summary rather than
discovered later.

## 7. Reversible, or flagged

Migrations, deletions, published artifacts, and format changes are called out
explicitly. If it cannot be undone, that belongs in the first line of the
summary, not the last.

## 8. Secrets and generated files

No credentials, tokens, or private paths. Generated files are not hand-edited.
