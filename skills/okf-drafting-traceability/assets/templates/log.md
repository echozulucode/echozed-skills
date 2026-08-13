# Log

OKF reserved file (`log.md`): an append-only chronological history for this directory, newest entries at
the top. It is not a concept document and takes **no frontmatter** at all (OKF v0.2 §9).

Date headings MUST use ISO 8601 `YYYY-MM-DD`. Entries are prose; the leading bold word
(`**Update**`, `**Creation**`, `**Deprecation**`) is a convention, not a requirement.

Use it to record meaningful drafting and status events; it complements, but does not replace, the
per-concept `correction_history`, the `generated`/`verified` trust fields, and the project's review
records.

## 2026-07-17

* **Creation**: Drafted [order authorization workflow](/concepts/order-authorization-workflow) from
  candidate `cand:order-authorization` (`review_status: needs_review`, derived `status: draft`). Three
  claims; `claim:auth-eligibility-first-003` labeled derived, confidence medium. Routed to review for
  SME `human:jane.doe`.
