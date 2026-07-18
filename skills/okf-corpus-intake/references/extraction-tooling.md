# Extraction tooling: recommended, never required

External tools make faithful extraction faster and richer, but this skill treats them as **optional
accelerants with graceful fallback** — never hard dependencies. The bundled scripts run on the Python
standard library alone. If a tool is installed, use it and record which one and what version produced
the extraction (provenance matters for reproducibility). If it is absent, extract what the standard
library can, and record the rest as uncertainty (see `unsupported-and-uncertainty.md`). Never let a
missing tool become a silent gap.

The through-line for all four tools: **they help you mirror the source; they do not curate it.** Their
output still gets recorded faithfully, with losses noted.

## Apache Tika — broad file-type detection + text/metadata

**When to use.** Tika is the widest net for "what is this file, and what text and metadata can I pull
from it?" across office formats, PDFs, email, archives, and hundreds of others. Reach for it first when
a corpus is heterogeneous and you need consistent detection + a text/metadata baseline before deciding
how to extract each class more precisely.

**Caveat.** Tika gives you *text and metadata*, not faithful structure. Reading order can scramble on
multi-column PDFs; tables often flatten; layout and styling are lost. It is a strong first pass and a
poor last word — treat its output as a floor to build on, not a finished extraction.

**Stdlib fallback.** For plain text, Markdown, CSV, JSON, and XML the standard library is enough
(`open`, `csv`, `json`, `xml.etree`). Office formats (`.docx`, `.pptx`, `.xlsx`) are ZIP containers of
XML: `zipfile` + `xml.etree.ElementTree` extracts the text runs, slide text, and cell values without any
third-party package. Detect type by extension and magic bytes. It is more code than calling Tika, but it
has zero install footprint and is fully reproducible.

## Pandoc — AST converter, LOSSY from rich formats to Markdown

**When to use.** Pandoc is excellent when the source is *already* structured markup (e.g. one Markdown
or HTML flavor to another) and you want a real document AST rather than a text scrape. Its `--to json`
AST is useful when you need to walk structure programmatically.

**Caveat (cite this every time).** Pandoc's own documentation warns that converting **from a more
expressive format to a simpler one (like Markdown) is lossy**: complex office layouts, nested tables,
footnotes, tracked changes, comments, embedded objects, and rich styling do not survive the trip. So
Pandoc is a fine converter *between* structured formats, but a risky "faithful extractor" *out of* rich
office documents. If you use it on a `.docx`, assume loss and record what was dropped — do not present
the Markdown as a complete mirror of the original.

**Stdlib fallback.** Use the `zipfile` + `xml.etree` approach above to pull text and structure directly
from the office XML, which keeps you closer to the source than a lossy Markdown conversion. For
HTML-like sources, `html.parser` in the standard library extracts text and headings.

## Tesseract — OCR for scanned content

**When to use.** Only when a source is a raster image of text — scanned PDFs, photographed pages,
image-only slides. If a PDF already has a real text layer, extract that instead; OCR of a
digitally-native PDF adds errors for no reason.

**Caveat.** OCR output is a *probabilistic guess*, not ground truth. Quality depends heavily on image
resolution, contrast, skew, and font. It needs image-quality control before (deskew, threshold,
adequate DPI) and human post-review after. Always capture per-region confidence where the engine
provides it, flag low-confidence spans, and record OCR as uncertainty — an OCR'd claim is never
high-confidence evidence until a human confirms it.

**Stdlib fallback.** There is no pure-stdlib OCR. When Tesseract is absent and a source is image-only,
you **cannot** faithfully extract it: register it in `sources/unsupported-sources.yaml` with reason
`ocr-required-tool-absent` and mark the manifest `status: unsupported`. Do not fabricate text.

## GROBID — structured technical / scientific PDFs

**When to use.** When the corpus includes technical or scientific PDFs where *structure* matters —
sectioned bodies, figures, tables, formulas, and especially bibliographic references. GROBID's
machine-learning models recover that structure far better than a flat text scrape, producing TEI-XML you
can anchor into by section.

**Caveat.** It is overkill for most corpora and adds a service dependency (it runs as a server). It
targets scholarly PDF conventions, so it is less useful for slide decks, spreadsheets, or arbitrary
business documents. Reserve it for a genuinely PDF-heavy technical corpus.

**Stdlib fallback.** Extract the PDF text layer with whatever is available; if none, treat as scanned
(Tesseract path above). Without GROBID you lose reliable section/figure/reference structure — record
that structural loss as uncertainty so downstream phases know the extraction is flat, not structured.

## Recording tool provenance

Whichever tool produced an extraction, note it in the extraction report: tool name, version, and any
non-default settings. Two reasons — a rerun must be reproducible, and if a tool is later found to
mis-handle a format, you need to know exactly which extractions to redo.
