"""Validate a project impact map and optionally create an offline HTML preview."""
import argparse
import html
import json
from pathlib import Path
import re

KINDS = ("work", "advance", "impact", "goal")
STATES = {
    "work": {"proposed", "demonstrated", "observed"},
    "advance": {"proposed", "demonstrated", "observed"},
    "impact": {"proposed", "observed"},
    "goal": {"proposed", "stated"},
}
RELATIONS = {
    ("work", "advance"): "enables",
    ("advance", "impact"): "contributes_to",
    ("impact", "goal"): "supports",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def fields(entry, names, context):
    need(isinstance(entry, dict), f"{context} must be an object")
    for name in names:
        val = entry.get(name)
        need(isinstance(val, str) and bool(val.strip()), f"{context}: missing {name}")


def rows(data, name):
    result = data.get(name)
    need(isinstance(result, list), f"{name} must be an array")
    need(all(isinstance(row, dict) for row in result), f"{name} must contain objects")
    return result


def by_id(entries, label):
    out = {}
    for e in entries:
        fields(e, ["id"], label)
        i = e["id"]
        need(bool(re.fullmatch(r"[a-z0-9][a-z0-9-]*", i)), f"invalid {label} ID: {i}")
        need(i not in out, f"duplicate {label} ID: {i}")
        out[i] = e
    return out


def refs(entry, evidence, context):
    r = entry.get("evidence")
    need(isinstance(r, list), f"{context}: evidence must be an array")
    need(all(isinstance(i, str) and i in evidence for i in r),
         f"{context}: unknown evidence ID")
    need(len(set(r)) == len(r), f"{context}: duplicate evidence")
    return r


def validate(data):
    need(isinstance(data, dict) and type(data.get("version")) is int
         and data["version"] == 1, "expected impact-map version 1")
    fields(data.get("review"), ("title", "period", "audience"), "review")
    evidence = by_id(rows(data, "evidence"), "evidence")
    nodes = by_id(rows(data, "nodes"), "node")
    edges = rows(data, "edges")
    need(bool(nodes), "map has no nodes")
    for e in evidence.values():
        fields(e, ("kind", "source", "note"), e["id"])
        need(e["kind"] in {"artifact", "interview", "observation"},
             f'{e["id"]}: invalid evidence kind')
    for n in nodes.values():
        nid = n["id"]
        fields(n, ("kind", "label", "detail", "state"), nid)
        need(n["kind"] in STATES and n["state"] in STATES[n["kind"]],
             f"{nid}: invalid kind/state")
        nr = refs(n, evidence, nid)
        need(n["state"] == "proposed" or bool(nr), f"{nid}: no supporting evidence")
        if n["kind"] == "impact" and n["state"] == "observed":
            need(any(evidence[i]["kind"] in {"interview", "observation"} for i in nr),
                 f"{nid}: observed impact needs an interview or observation, not just an artifact")
        tags = n.get("tags", [])
        need(isinstance(tags, list) and all(isinstance(t, str) and t.strip() for t in tags),
             f"{nid}: tags must be nonempty strings")
    seen, groups = set(), {}
    for e in edges:
        fields(e, ("from", "to", "relation", "why"), "edge")
        a, b = e["from"], e["to"]
        label = f"{a} -> {b}"
        need(a in nodes and b in nodes, f"{label}: dangling node")
        need(RELATIONS.get((nodes[a]["kind"], nodes[b]["kind"])) == e["relation"],
             f"{label}: invalid relation between these layers")
        need((a, b) not in seen, f"{label}: duplicate edge")
        seen.add((a, b))
        refs(e, evidence, label)
        if "joint_group" in e:
            fields(e, ("joint_group",), label)
            groups.setdefault((b, e["joint_group"]), set()).add(a)
    for (dst, group), sources in groups.items():
        need(len(sources) >= 2, f"{dst}: joint group {group} needs at least two contributors")
    return nodes, edges, evidence


def clip(value, limit=29):
    return value if len(value) <= limit else value[:limit-1] + "\u2026"


def render(data):
    nodes, edges, evidence = validate(data)
    esc = html.escape
    review = data["review"]
    names = ("Work", "Advances", "Impact", "Goals")
    columns = [[n for n in nodes.values() if n["kind"] == k] for k in KINDS]
    h = 130 + 88 * max(map(len, columns))
    coords = {n["id"]: (24 + c * 288, 64 + r * 88)
              for c, col in enumerate(columns) for r, n in enumerate(col)}
    colors = ("#60a5fa", "#5eead4", "#fbbf24", "#c4b5fd")
    body = [
        '<svg viewBox="0 0 1152 %d" role="group" aria-label="Four-column project impact map">' % h,
        '<title>Work, advances, impacts, and goals</title>',
    ]
    for e in edges:
        x, y = coords[e["from"]]
        x2, y2 = coords[e["to"]]
        x += 228
        y += 26
        y2 += 26
        mid = (x + x2) / 2
        dashed = ' stroke-dasharray="4 5"' if not e["evidence"] else ""
        body.append(f'<path d="M{x},{y} C{mid},{y} {mid},{y2} {x2},{y2}"{dashed}><title>'
                    f'{esc(e["why"])}</title></path>')
    for c, col in enumerate(columns):
        body.append(f'<text x="{24+c*288}" y="33" class="heading">{names[c]}</text>')
        for n in col:
            x, y = coords[n["id"]]
            color = colors[c]
            label = esc(n["label"])
            body.append(f'<a href="#node-{n["id"]}" aria-label="{label}"><title>{label}</title>'
                        f'<rect x="{x}" y="{y}" width="228" height="52" rx="8" fill="#142138" stroke="{color}"/>'
                        f'<text x="{x+10}" y="{y+22}">{esc(clip(n["label"]))}</text>'
                        f'<text x="{x+10}" y="{y+41}" class="state">{n["state"]}</text></a>')
    body.append("</svg>")
    detail = []
    for n in nodes.values():
        nid = n["id"]
        links = []
        for e in edges:
            if nid not in (e["from"], e["to"]):
                continue
            other = e["to"] if e["from"] == nid else e["from"]
            prefix = "To" if e["from"] == nid else "From"
            proof = ", ".join(e["evidence"]) or "tentative"
            joint = f'; joint group: {e["joint_group"]}' if "joint_group" in e else ""
            links.append(f'<li>{prefix} <a href="#node-{other}">{esc(nodes[other]["label"])}</a>: '
                         f'{esc(e["why"])} <small>({esc(proof + joint)})</small></li>')
        detail.append(f'<article id="node-{nid}"><h3>{esc(n["label"])}</h3>'
                      f'<small>{esc(n["kind"])} / {esc(n["state"])}</small>'
                      f'<p>{esc(n["detail"])}</p>'
                      f'<p>Evidence: {esc(", ".join(n["evidence"]) or "not yet recorded")}</p>'
                      f'<ul>{"".join(links)}</ul></article>')
    ledger = "".join(f'<li><strong>{e["id"]}</strong> ({esc(e["kind"])}): '
                     f'{esc(e["note"])} <small>{esc(e["source"])}</small></li>'
                     for e in evidence.values())
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(review["title"])}</title>
<style>
body{{background:#0b1324;color:#eaf2ff;font:16px system-ui;margin:24px;max-width:1200px}}
a{{color:#9cd5ff}} a:focus-visible{{outline:2px solid #fafafa}}
.viewport{{overflow:auto;border:1px solid #334767;border-radius:12px}}
svg{{display:block;width:100%;min-width:1000px}} svg text{{fill:#eff6ff;font-size:14px}}
svg .heading{{font-weight:700;font-size:19px}} svg .state{{fill:#b9c6dc;font-size:12px}}
svg path{{fill:none;stroke:#8599bb;stroke-width:1.8}} svg a:hover rect,svg a:focus rect{{fill:#293d5f}}
article{{padding:12px 16px;margin:12px 0;border:1px solid #334767;border-radius:8px}}
article:target{{border-color:#ffd36c;background:#1d2b43}} article h3{{margin:0 0 4px}}
small{{color:#cad7ee}} li small{{display:inline}} h1{{margin-bottom:3px}}
</style><main>
<h1>{esc(review["title"])}</h1><p>{esc(review["period"])} | {esc(review["audience"])}</p>
<p>Select a card for its claim and links. Dashed links are tentative. Width shows no amount of impact.</p>
<div class="viewport" tabindex="0" aria-label="Scrollable relationship diagram">{''.join(body)}</div>
<h2>Claims and relationships</h2>{''.join(detail)}
<h2>Evidence ledger</h2><ul>{ledger}</ul>
</main></html>"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--html", type=Path, help="Create a new offline preview; never overwrite")
    a = p.parse_args()
    try:
        data = json.loads(a.input.read_text(encoding="utf-8"))
        nodes, edges, evidence = validate(data)
        if a.html:
            preview = render(data)
            with a.html.open("x", encoding="utf-8") as f:
                f.write(preview)

        print(f"{len(nodes)} nodes, {len(edges)} relationships, {len(evidence)} evidence entries")
        return 0
    except (OSError, ValueError) as exc:
        p.exit(2, f"{exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
