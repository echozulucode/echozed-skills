# ADR Guide

## When to Write an ADR

Write an ADR for decisions that:
- Change system architecture
- Select technology/framework
- Have significant trade-offs
- Impact multiple components
- Will be questioned later ("Why did we do it this way?")
- Reject obvious alternatives
- Supersede previous decisions

## ADR Numbering

Use sequential 4-digit numbers: `0001-title.md`, `0002-title.md`

## Template

See `templates/adr-template.md`

## Status Values

- **Proposed**: Under discussion
- **Accepted**: Approved and active
- **Superseded**: Replaced by newer ADR (link to it)
- **Deprecated**: No longer recommended

## Examples

**Good ADR titles**:
- `0001-use-zeromq-for-service-ipc.md`
- `0002-adopt-sequential-array-udp-format.md`
- `0003-separate-live-and-demo-modes.md`

**What NOT to document as ADR**:
- Implementation details (belongs in component docs)
- Temporary experiments
- Obvious decisions with no alternatives
- Bug fixes (belongs in commit messages)
