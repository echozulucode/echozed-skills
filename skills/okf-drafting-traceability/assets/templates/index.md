# Concepts

OKF reserved file (`index.md`): a human- and machine-navigable listing for this directory, used for
progressive disclosure. It is not a concept document and is not subject to the `type`-required
conformance check.

**No frontmatter.** OKF v0.2 §8 permits frontmatter in exactly one index file — the **bundle root**
`index.md` — and there only the single key `okf_version`. A directory `index.md` carrying
`type`/`title`/`description` is non-conforming, and published validators reject a bundle-root index that
carries anything else. (v0.1 was self-contradictory here; v0.2 resolved it. If you are migrating a v0.1
bundle, deleting these blocks is a required step.)

For the bundle root only:

```markdown
---
okf_version: "0.2"
---

# Knowledge bundle
...
```

Entries should carry the linked concept's `description` from its frontmatter, so a reader can decide what
to open without opening it:

- [Order authorization workflow](/concepts/order-authorization-workflow) — implemented authorization
  sequence for card-not-present checkout.
- [Partner API orders contract](/concepts/partner-api-orders) — the published contract the
  authorization behavior implements.
