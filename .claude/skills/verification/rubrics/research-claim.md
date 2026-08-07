# Rubric: research claim

For anything asserted as fact — a version, a price, a limit, a legal
requirement, a competitor's behaviour, a benchmark.

Score pass / weak / fail. Any `fail` means the claim is not ready to publish.

## 1. Source is primary

The organisation that owns the fact: the vendor's own docs, the filing, the
specification, the maintainer's release notes. **Weak:** a reputable secondary
report. **Fail:** a blog summary, an aggregator, an LLM's recollection, or a URL
that was never fetched.

## 2. The source says what the claim says

Read the cited text against the claim. Common failures: the number is for a
different tier, the limit is per-account rather than per-request, the quote is
from a proposal rather than the final version.

## 3. Dated

When was it true, and when was it retrieved? A fact with no date cannot be
rechecked, and prices, limits, and APIs all move.

## 4. Uncertainty survives the summary

Where the source hedges, the claim hedges. **Fail:** a range presented as a
point, or a projection presented as a measurement.

## 5. Gaps are named, not smoothed

Where the source could not be reached, the claim says so and states what someone
would need to pull. An approximation offered in place of a gap is the most
consequential failure here, because it is the one that looks like an answer.

## 6. Scoped

Region, version, plan, and date range are explicit. A claim that is silently
current-only or silently US-only will be applied where it does not hold.
