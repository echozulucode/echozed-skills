#!/usr/bin/env python3
"""
Shared helpers for the OKF orchestrator scripts. Standard library only.

YAML handling: uses PyYAML when it is importable (robust), and otherwise falls back to a small parser
that covers the subset this suite emits (scalars, nested maps by indentation, block and inline
sequences, inline maps, comments, quoted strings). The fallback is intentionally conservative: if it
meets something it does not understand it raises, so a silent misparse never corrupts the ledger.

Every OKF skill ships a copy of this module so each skill stays self-contained and installable on its
own. Keep the copies in sync when the anchor grammar or schema field names change.

Targets OKF v0.2 / organizational profile 2.0.0. The v0.2 helpers (`valid_actor`, `derive_status`,
`source_id`, `normalize_verified`, `trust_tier`) are shared deliberately: the source-id derivation in
particular MUST be identical in intake and drafting, or footnote labels stop resolving.
"""

import json
import re
from pathlib import Path

# ---------------------------------------------------------------------------
# YAML load/dump
# ---------------------------------------------------------------------------

try:  # Prefer PyYAML when present.
    import yaml as _pyyaml
except Exception:  # pragma: no cover - environment dependent
    _pyyaml = None


def _coerce_scalar(text):
    t = text.strip()
    if t == "" or t == "~" or t.lower() == "null":
        return None
    if t.lower() == "true":
        return True
    if t.lower() == "false":
        return False
    if (t[0] == '"' and t[-1] == '"') or (t[0] == "'" and t[-1] == "'"):
        return t[1:-1]
    try:
        return int(t)
    except ValueError:
        pass
    try:
        return float(t)
    except ValueError:
        pass
    return t


def _parse_flow(text):
    """Parse an inline flow collection: [a, b] or {k: v, ...}. No nested flow beyond one level."""
    t = text.strip()
    if t.startswith("[") and t.endswith("]"):
        inner = t[1:-1].strip()
        if not inner:
            return []
        return [_coerce_scalar(p) for p in _split_top(inner)]
    if t.startswith("{") and t.endswith("}"):
        inner = t[1:-1].strip()
        out = {}
        if not inner:
            return out
        for part in _split_top(inner):
            if ":" not in part:
                raise ValueError("bad inline map entry: %r" % part)
            k, v = part.split(":", 1)
            out[k.strip()] = _coerce_scalar(v)
        return out
    return _coerce_scalar(t)


def _split_top(text):
    """Split on commas not inside brackets/quotes."""
    parts, depth, buf, quote = [], 0, [], None
    for ch in text:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            buf.append(ch)
        elif ch in "[{":
            depth += 1
            buf.append(ch)
        elif ch in "]}":
            depth -= 1
            buf.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip() != ""]


def _strip_comment(line):
    # In YAML a `#` only starts a comment at line start or when preceded by whitespace. A `#` inside a
    # token (e.g. an anchor like repo:name@commit#symbol) is a literal character, not a comment.
    out, quote, prev = [], None, ""
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            out.append(ch)
        elif ch == "#" and (prev == "" or prev.isspace()):
            break
        else:
            out.append(ch)
        prev = ch
    return "".join(out).rstrip()


def _mini_yaml(text):
    """Minimal YAML-subset parser. Returns dict/list/scalar."""
    raw_lines = text.splitlines()
    lines = []
    for ln in raw_lines:
        s = _strip_comment(ln)
        if s.strip() == "":
            continue
        if s.lstrip().startswith("---") or s.lstrip().startswith("..."):
            continue
        indent = len(ln) - len(ln.lstrip(" "))
        lines.append((indent, s.strip()))

    def parse_block(start, base_indent):
        items = None
        mapping = None
        i = start
        while i < len(lines):
            indent, content = lines[i]
            if indent < base_indent:
                break
            if indent > base_indent:
                # Should have been consumed by a child parse; skip defensively.
                i += 1
                continue
            if content.startswith("- "):
                if items is None:
                    items = []
                item_text = content[2:].strip()
                if ":" in item_text and not (item_text.startswith("[") or item_text.startswith("{")):
                    # inline map on the dash line, possibly with following deeper keys
                    key, val = item_text.split(":", 1)
                    entry = {key.strip(): _value_or_block(val, i, indent)}
                    i, extra = _consume_children(i + 1, indent, entry)
                    items.append(entry)
                    continue
                else:
                    items.append(_parse_flow(item_text))
                    i += 1
                    continue
            elif content == "-":
                if items is None:
                    items = []
                child, i = parse_block(i + 1, base_indent + 2)
                items.append(child)
                continue
            else:
                if mapping is None:
                    mapping = {}
                if ":" not in content:
                    raise ValueError("cannot parse line: %r" % content)
                key, val = content.split(":", 1)
                key = key.strip()
                val = val.strip()
                if val == "":
                    # nested block follows
                    child, i = parse_block(i + 1, _next_indent(i + 1, indent))
                    mapping[key] = child if child is not None else None
                    continue
                else:
                    mapping[key] = _parse_flow(val)
                    i += 1
                    continue
        if items is not None:
            return items, i
        return mapping, i

    def _next_indent(idx, parent_indent):
        if idx < len(lines) and lines[idx][0] > parent_indent:
            return lines[idx][0]
        return parent_indent + 2

    def _value_or_block(val, idx, indent):
        v = val.strip()
        if v:
            return _parse_flow(v)
        return None

    def _consume_children(idx, dash_indent, entry):
        # consume deeper key lines belonging to an inline-map list entry
        i = idx
        while i < len(lines):
            indent, content = lines[i]
            if indent <= dash_indent:
                break
            if ":" in content and not content.startswith("- "):
                key, val = content.split(":", 1)
                key = key.strip()
                val = val.strip()
                if val == "":
                    child, i = parse_block(i + 1, _next_indent(i + 1, indent))
                    entry[key] = child
                else:
                    entry[key] = _parse_flow(val)
                    i += 1
            else:
                break
        return i, entry

    if not lines:
        return None
    result, _ = parse_block(0, lines[0][0])
    return result


def load_yaml(source):
    """Load YAML from a path or a string."""
    if isinstance(source, Path) or (isinstance(source, str) and "\n" not in source and Path(source).exists()):
        text = Path(source).read_text(encoding="utf-8")
    else:
        text = source
    if _pyyaml is not None:
        return _pyyaml.safe_load(text)
    return _mini_yaml(text)


def _mini_dump(obj, indent=0):
    pad = "  " * indent
    lines = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)) and v:
                lines.append("%s%s:" % (pad, k))
                lines.append(_mini_dump(v, indent + 1))
            else:
                lines.append("%s%s: %s" % (pad, k, _scalar_out(v)))
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, (dict, list)) and item:
                block = _mini_dump(item, indent + 1)
                block = block[len(pad) + 2:]  # splice dash onto first line
                lines.append("%s- %s" % (pad, block.lstrip()))
            else:
                lines.append("%s- %s" % (pad, _scalar_out(item)))
    else:
        return "%s%s" % (pad, _scalar_out(obj))
    return "\n".join(lines)


def _scalar_out(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    s = str(v)
    if s == "" or any(c in s for c in ":#[]{}") or s.strip() != s:
        return '"%s"' % s.replace('"', '\\"')
    return s


def dump_yaml(obj):
    if _pyyaml is not None:
        return _pyyaml.safe_dump(obj, sort_keys=False, default_flow_style=False)
    return _mini_dump(obj) + "\n"


# ---------------------------------------------------------------------------
# Frontmatter
# ---------------------------------------------------------------------------

_FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)


def read_frontmatter(md_text):
    """Return (frontmatter_dict_or_None, body_str)."""
    m = _FM_RE.match(md_text)
    if not m:
        return None, md_text
    fm = load_yaml(m.group(1)) or {}
    return fm, m.group(2)


# ---------------------------------------------------------------------------
# Anchors
# ---------------------------------------------------------------------------

ANCHOR_PATTERNS = {
    "repo": re.compile(r"^repo:[A-Za-z0-9._\-]+@[0-9a-fA-F]{7,40}#.+$"),
    "spec": re.compile(r"^spec:[A-Za-z0-9._\-]+@[^#]+#.+$"),
    "model": re.compile(r"^model:[A-Za-z0-9._\-/]+#[^@]+@.+$"),
    "doc": re.compile(r"^doc:[0-9a-fA-F]{8,64}#.+$"),
    "diagram": re.compile(r"^diagram:[^#]+#.+$"),
    "sme": re.compile(r"^sme:[A-Za-z0-9._\-]+@.+$"),
}


def valid_anchor(anchor):
    if not isinstance(anchor, str):
        return False
    prefix = anchor.split(":", 1)[0] if ":" in anchor else ""
    pat = ANCHOR_PATTERNS.get(prefix)
    return bool(pat and pat.match(anchor))


# ---------------------------------------------------------------------------
# OKF v0.2 families (profile 2.0.0)
# ---------------------------------------------------------------------------

# OKF v0.2 §7 actor convention. Trust tiering keys off the literal `human:` prefix, so the
# check is on the prefix, not on what looks like a person's name.
ACTOR_RE = re.compile(r"^(?:human:[A-Za-z0-9._\-]+|process:[A-Za-z0-9._\-]+|[A-Za-z0-9._\-]+/[A-Za-z0-9._\-]+)$")

# OKF v0.2 §5.4. `status` is derived from the profile's `review_status`; never hand-set.
STATUS_VALUES = ("draft", "stable", "deprecated")
REVIEW_STATUS_VALUES = (
    "draft", "needs_review", "reviewed", "approved", "disputed", "superseded", "invalidated",
)
_REVIEW_STATUS_TO_STATUS = {
    "draft": "draft",
    "needs_review": "draft",
    "disputed": "draft",
    "reviewed": "stable",
    "approved": "stable",
    "superseded": "deprecated",
    "invalidated": "deprecated",
    # Generated catalog documents that were never routed through review.
    "indexed": "stable",
}

_SCHEME_RE = re.compile(r"^(?:doc|repo|spec|model|diagram|sme):")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def valid_actor(value):
    """True when `value` follows the OKF v0.2 §7 actor convention."""
    return isinstance(value, str) and bool(ACTOR_RE.match(value.strip()))


def derive_status(review_status):
    """Map the profile's governance `review_status` onto the OKF v0.2 `status` vocabulary."""
    return _REVIEW_STATUS_TO_STATUS.get(review_status)


def source_id(anchor):
    """Derive a stable `sources[].id` (and markdown footnote label) from an anchor.

    Strip the scheme, lowercase, collapse every run of non-alphanumerics to a single hyphen.
    The FULL hash is kept, never a prefix, so two anchors cannot collide on an id.
    """
    if not isinstance(anchor, str):
        raise TypeError("anchor must be a string")
    text = _SCHEME_RE.sub("", anchor.strip()).lower()
    return _NON_ALNUM_RE.sub("-", text).strip("-")


def normalize_verified(fm):
    """Return `verified` as a list of {by, at}.

    OKF v0.2 §5.2/§11: a consumer MUST treat a bare mapping as a one-element list.
    """
    value = (fm or {}).get("verified")
    if value is None:
        return []
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list):
        return value
    raise ValueError("`verified` must be a mapping or a list of mappings, got %r" % type(value).__name__)


def trust_tier(fm):
    """Derive the OKF v0.2 §5.3 trust tier. Derived, never stored."""
    events = normalize_verified(fm)
    if not events:
        return "unverified"
    for event in events:
        by = event.get("by") if isinstance(event, dict) else None
        if isinstance(by, str) and by.startswith("human:"):
            return "human-reviewed"
    return "machine-confirmed"


# ---------------------------------------------------------------------------
# Misc
# ---------------------------------------------------------------------------

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def iter_files(root, suffixes):
    root = Path(root)
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in suffixes:
            yield p
