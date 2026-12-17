# Echo Zed Skills

A collection of reusable Agent Skills for requirements, project documentation, and curated knowledge.

| Area | Skills |
| --- | --- |
| Behavior and requirements | bdd-gherkin-feature-author |
| Curated knowledge (OKF) | okf-corpus-intake, okf-drafting-traceability, okf-project-orchestrator, okf-repo-model-mapper, okf-review-maintenance, okf-topic-curation-planner |
| Project practices and communication | organize-my-docs, project-docs, project-impact-review, technical-storytelling, minto-pyramid-brief |
| One-page design | one-page-designs (editor-independent), onepage-page-builder (OnePage application) |

Each skill lives in `skills/<name>/`. Read its `SKILL.md` for prerequisites, workflow, and sample tasks. To try locally with the Skills CLI, use `npx skills add . --list` from the repository root and select a skill. Review bundled scripts before running them; some local workflows write files. Use synthetic examples and keep real inputs and generated reports private unless cleared.

For OKF, choose the project's declared specification version before authoring. The 0.3 path supports drafting, explicit migration staging, and dry release eligibility checks. It does not publish or certify claims. Use the six OKF skills together for the full workflow.

## License

Original collection material is available under [MIT](LICENSE), except for separately licensed material. The OnePage builder adaptation in [skills/onepage-page-builder](skills/onepage-page-builder/) retains its [Apache-2.0 license](skills/onepage-page-builder/LICENSE). References to external works do not grant rights to those works.
