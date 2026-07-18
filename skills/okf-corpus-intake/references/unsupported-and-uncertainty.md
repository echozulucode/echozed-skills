# Unsupported formats and extraction uncertainty

The two most damaging failures in intake are both silent: a source you quietly dropped because you could
not parse it, and an extraction you presented as complete when it was not. Both put an invisible hole
under every downstream claim. This reference is about making those holes **visible and managed** instead.

Guiding stance: **an honest, recorded gap is a managed risk; an invisible gap is a landmine.** Later
phases can plan around a source you flagged as unsupported or an extraction you flagged as 60% complete.
They cannot plan around a gap they do not know exists.

## Registering an unsupported format

A source is *unsupported* when there is no faithful extraction path available right now — a proprietary
binary (CAD, a vendor project file), an encrypted or password-protected archive, a video or audio file,
or a scanned image when no OCR tool is installed. Do not fake extraction and do not silently skip it.

Two things happen together:

1. Set the source manifest `status: unsupported`.
2. Add an entry to `sources/unsupported-sources.yaml` (shape in
   `assets/templates/unsupported-sources.yaml`) recording:
   - `source_id` and `path` — what it is and where.
   - `reason` — why it cannot be extracted (a short controlled phrase such as
     `proprietary-binary`, `encrypted`, `ocr-required-tool-absent`, `no-text-layer`,
     `unsupported-media`, `access-denied`).
   - `attempted` — what you tried (tools run, and why each failed).
   - `manual_action` — what a human would need to do to unblock it (install a tool, obtain a password,
     export to an open format, request access).
   - `blocking` — whether anything in scope depends on this source (helps the orchestrator prioritize).

Registering a source as unsupported is not a failure of the run — it is a correct, auditable outcome.
The failure would be pretending it was not there.

## Recording extraction uncertainty

Even supported formats extract imperfectly. Record every gap honestly rather than rounding up to
"done". Uncertainty is per-source, and each item should say *what* was uncertain, *where*, and *how bad*.

Common uncertainty kinds to capture:

| Kind | When to record it |
|---|---|
| `ocr_low_confidence` | OCR produced text below a confidence threshold; include the span and score |
| `ocr_region_skipped` | An image region could not be OCR'd at all |
| `table_flattened` | A table lost its row/column structure in extraction |
| `formula_lost` | An equation or formula could not be captured as text |
| `embedded_object` | An embedded chart/object/OLE item was not extracted |
| `reading_order_uncertain` | Multi-column or complex layout may have scrambled order |
| `encoding_guessed` | Character encoding was inferred, not declared |
| `page_skipped` | A page/slide/sheet was not extractable |
| `structure_flat` | Section/figure structure was lost (e.g. no GROBID for a technical PDF) |
| `lossy_conversion` | A rich format was converted through a lossy path (e.g. Pandoc to Markdown) |

For each item, record: `location` (page/slide/sheet/heading), `severity` (`low`/`medium`/`high`), and a
one-line `note` in plain language describing the loss. Do **not** interpret or fill the gap — describing
the loss is faithful; guessing the missing content is curation, which is out of bounds here.

## The extraction report

One report per source (or a rolled-up report per batch) captures completeness and uncertainty. Use
`assets/templates/extraction-report.yaml`. The shape:

```yaml
source_id: doc:3f9a1c8b7e2d
path: docs/authorization-design.pdf
extractor:
  tool: tesseract            # or pdf-text-layer, zipfile-xml, pandoc, grobid, stdlib
  version: "5.3.4"
  settings: "--dpi 300 --psm 6"
completeness:
  units_total: 24            # pages / slides / sheets
  units_extracted: 22
  units_skipped: 2
  percent: 92
  anchors_emitted: 41
uncertainty:
  - kind: ocr_low_confidence
    location: page=17
    severity: high
    note: "Scanned page, faint print; several field names below 60% confidence."
  - kind: page_skipped
    location: page=20
    severity: high
    note: "Full-page diagram image; no text layer, OCR produced noise only."
status: extracted            # or partial, unsupported
notes: >-
  Text layer used for pp.1-16; OCR for pp.17-19; p.20 diagram registered separately.
```

`scripts/extraction_report.py` summarizes `extraction/normalized/` completeness and gathers recorded
uncertainty items into `extraction/reports/`, so the human-authored per-source notes and the
machine-computed roll-up live side by side.

## Why this discipline pays off

Downstream, the drafting skill refuses to publish a claim whose only evidence is a high-severity
uncertainty span until a human confirms it, and the review skill routes low-confidence OCR to an SME.
None of that can happen unless intake recorded the uncertainty in the first place. Faithful extraction
plus honest uncertainty is exactly what lets a later reader trust — or correctly distrust — each piece
of evidence.
