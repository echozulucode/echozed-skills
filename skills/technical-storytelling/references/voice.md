# Optional voice interface

Use this reference when writing in a named author's voice, applying a style profile, or coordinating with a personal-brand skill. Voice follows purpose, evidence, and structure. It cannot authorize invented facts, causal overstatement, erased uncertainty, or false attribution.

## Resolve the profile

Prefer the user's current explicit instructions, then an applicable supplied profile, then patterns supported by their writing samples. If an available personal-brand skill applies, read and use it according to its instructions; do not assume it is installed. No external skill is a runtime dependency.

Use only fields needed for this task. Do not require the user to fill in this schema:

```yaml
voice_profile:
  author: optional
  tone: []
  formality: optional
  sentence_preferences: []
  preferred_vocabulary: []
  prohibited_forms: []
  uncertainty_style: optional
  evidence_style: optional
  attribution_preferences: optional
```

The storytelling skill owns audience purpose, factual boundaries, structure, explanatory examples, and medium fit. A brand/style profile owns phrasing, rhythm, vocabulary, and presentation of the author's established voice. When a requested stylistic shortcut would distort a claim, keep the claim accurate and find a different phrasing.

Without a profile, preserve the source's recognizable register and use clear language appropriate to its audience. Do not impose one author's punctuation restrictions on all users. For fiction, honor narrator, genre, character voice, and creative brief; characters need not sound like the author or an engineering memo.

## Eric-specific fallback

Apply this fallback only when the requested artifact is written **for Eric Zimmerman in his professional voice**, and no more specific current instruction or applicable profile supersedes it:

- Calm, direct, structured, grounded in engineering practice.
- Favor reliability, ownership, stewardship, explicit tradeoffs, and durable design intent when relevant to the subject.
- Preserve technical depth, evidence boundaries, and honest uncertainty.
- Use plain language; avoid hype, artificial drama, generic motivational language, and invented personal experience.
- In the authored artifact, avoid em dashes, emoji, and exclamation points.

The installed `eric-zimmerman-personal-brand` skill, when available and applicable, can supply richer guidance. Do not copy its entire text into this skill or claim to have consulted it without reading it. Eric-specific fallback rules do not apply merely because Eric requested a fictional story or an artifact in someone else's voice.

## Final voice check

Ask whether changes preserved the author's position, level of certainty, technical meaning, and credit to collaborators. Prefer a small voice correction over replacing all prose with a generic polished register. Explain a meaningful departure from a requested style only when it affects the result.
