---
name: onepage-page-builder
description: Build, redraw, or review editable OnePage .opd sheets using the native OnePage editor, MCP, or CLI. Lead with game design, then software/product design and general diagramming. Use for OnePage-specific layout, document safety, previews, and editable export workflows.
compatibility: Requires access to the OnePage editor, its MCP, or its CLI on the working machine. For MCP, use the tool catalog and schema that the running build advertises.
---

# Build in OnePage

This portable edition adapts the OnePage project's page-builder for use outside its source checkout. It retains the Apache-2.0 license for this directory. The private development trials, fixtures, and script bridge are not required.

1. **Choose the brief.** Use [the base use cases](reference/base-use-cases.md). Frame one goal and a reading path before you draw. If available, use `one-page-designs` for tool-independent composition.
   For a substantial design, use the [dense sheet recipe](reference/recipe-dense-design-sheet.md): a dominant central flow, layout or mechanism plus only the support panels needed to explain choices and rules. Respect the user's preferred scope, focal point and reading size.
2. **Choose a safe document session.** Start headless for a new page in a scratch folder. For an existing page, review read-only by default and create a copy for redraw. Attach to a live desktop only when requested and when the correct document has opted into Automation; an attached server can edit unsaved work. Don't share a write target across sessions.
3. **Inspect the active tools.** Read MCP discovery/initialization instructions and the installed tool schemas. Fetch the current revision before each group of writes. On revision conflict, re-read and re-plan rather than replaying a stale transaction blindly. Don't guess tool parameters or rely on old tool counts.
4. **Build in reviewable passes.** Follow the [build and review loop](reference/build-review-loop.md) for the page spec, visual inspection, and separate edit-copy test. Lay out before decorating. Build semantic sections and named relationships, reusable components where repeated, and kept layouts for content that should reflow. Prefer theme tokens. Give connectors a readable direction and check which object each leader actually reaches. Add an unobtrusive ID, revision, ISO date, and owner when the sheet will circulate.
   For a new editable document, default to 17 × 11 in landscape. Design for readable actual-size reference copies; use that same vector page for digital zoom or uniform plotter enlargement. Use the [print preflight](reference/plotter-proof.md) for format, final type scale, and proofing.
5. **Verify the saved result.** Render and inspect the picture at reading size. Check clipping, routing, broken labels, overlapping marks, information hierarchy, and facts. Zero automated collisions does not prove good routes or correct meaning. Save a new editable `.opd`, reopen it in a clean session, then generate the requested PDF/PNG/SVG exports from the saved file. Don't imply arbitrary Visio or draw.io round-trip.

Start with [OnePage's official release channel](https://github.com/echozulucode/onepage-releases/releases). Confirm platform and build before relying on a feature. Report what was saved and checked, and state meaningful caveats.

Use [Lantern Courier](examples/lantern-courier/README.md) as the focused game-mechanic and tabloid handout example: an illustrated map, two paths, legible feedback and reset rules. Compare the [illustrated Lemonade Stand board](examples/lemonade-stand/atlas/README.md) for the larger scope of a complete game concept; its oversize canvas is a screen study, not the normal authoring dimensions.
