# Documentation Health Checklist

## Structure Health

- [ ] 4-layer structure exists (context, design, docs, ai)
- [ ] No scattered markdown in root (except README)
- [ ] `doc-map.yaml` present and accurate
- [ ] Each major directory has README

## Content Health

**Context Layer**:
- [ ] requirements.md explains why system exists
- [ ] architecture.md shows major components
- [ ] glossary.md defines domain terms

**Design Layer**:
- [ ] ADRs exist for major decisions
- [ ] Component designs for key services
- [ ] Interface specs for APIs/protocols

**Docs Layer**:
- [ ] setup.md for developer onboarding
- [ ] build.md for build instructions
- [ ] testing.md for test procedures

**AI Layer**:
- [ ] ai/drafts/ exists for temporary output
- [ ] No AI drafts polluting other layers

## Quality Checks

- [ ] No duplicate content across files
- [ ] Links are not broken
- [ ] Files use lower-kebab-case naming
- [ ] Authority levels are appropriate
- [ ] No obsolete/stale docs (or archived properly)
