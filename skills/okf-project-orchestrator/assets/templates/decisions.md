# Decisions log (append-only)

Record scope, authority, and triage decisions here. This is the human-owned narrative that Git history
alone cannot capture — *why* a source was excluded, *why* a contradiction was resolved a certain way,
*who* approved an authority call. Append; never rewrite.

## Format

### YYYY-MM-DD — short title
- **Decision**: what was decided.
- **Context**: what prompted it.
- **Owner**: who made the call.
- **Affects**: source ids / candidate ids / concept ids.

---

### 2026-07-17 — Pilot scope set
- **Decision**: Pilot covers the payments authorization subsystem across payments-core and partner-api.
- **Context**: Highest-risk cross-service path; good test of contract-vs-implementation authority.
- **Owner**: CHANGE-ME lead.
- **Affects**: repo:payments-core, repo:partner-api.
