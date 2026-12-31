#!/usr/bin/env python3
"""Draw diagrams/<name>.svg from each diagrams/<name>.json.

{
  "title": "Short title",
  "steps": [{"icon": "user", "label": "Visitor", "note": "what it does here, or [\"two\", \"lines\"]"}, ...],
  "links": ["label on the arrow after each step, or an empty string", ...],
  "highlight": 0,                       optional: the link that matters most
  "zone": {"from": 2, "label": "..."},  optional: a frame around that step and the ones after it
  "caption": "the point, in a sentence or [\"two\", \"lines\"]",
  "fork": [{"label": "...", "note": "...", "good": true}, {...}]   optional: two endings, side by side
}

Boxes are numbered in order, to match the numbered list on the page. Pictures are 420 wide, so text stays readable on a phone. Long text is refused rather than shrunk.
"""

import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, LEFT, GAP = 420, 32, 62
LIMITS = {"title": 34, "label": 22, "note": 33, "link": 28, "zone": 20, "caption": 46, "fork label": 14, "fork note": 20}
ICONS = {  # 24x24 line drawings
    "user": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-4 3.5-6 8-6s8 2 8 6",
    "cloud": "M7 18h10a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.2 9.6 4.2 4.2 0 0 0 7 18z",
    "plug": "M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4",
    "app": "M3 5h18v14H3zM3 9h18M6 7h.01M9 7h.01",
    "server": "M4 4h16v7H4zM4 13h16v7H4zM8 7.5h.01M8 16.5h.01",
    "database": "M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3",
    "shield": "M12 3l8 3v6c0 5-3.4 8-8 9-4.600-1-8-4-8-9V6zM8.500 12l2.500 2.500 4.500-5",
    "key": "M8 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 12h9M18 12v4M15 12v3",
    "lock": "M5 11h14v10H5zM8 11V8a4 4 0 0 1 8 0v3M12 15v2",
    "clock": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3.500 2",
    "file": "M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6",
    "code": "M8 7l-5 5 5 5M16 7l5 5-5 5M13.500 5l-3 14",
    "repeat": "M4 12a8 8 0 0 1 14-5.300L20 9M20 4v5h-5M20 12a8 8 0 0 1-14 5.300L4 15M4 20v-5h5",
    "check": "M5 12.500l4.500 4.500L19 7.500",
    "cross": "M6.500 6.500l11 11M17.500 6.500l-11 11",
}
HUES = {  # icon: (strong color, tint). Color says what kind of thing a box is.
    **dict.fromkeys(["user"], ("#2563eb", "#e8f0ff")),  # people: blue
    **dict.fromkeys(["cloud"], ("#7c3aed", "#f2ebff")),  # the internet: purple
    **dict.fromkeys(["plug", "repeat", "clock"], ("#c2570c", "#fff0e2")),  # connections and timing: orange
    **dict.fromkeys(["app", "server", "code", "check"], ("#15803d", "#e6f8ec")),  # things that run: green
    **dict.fromkeys(["database", "file"], ("#0f7f86", "#e0f7f7")),  # data: teal
    **dict.fromkeys(["shield", "key", "lock"], ("#a16207", "#fff6d6")),  # security: gold
    **dict.fromkeys(["cross"], ("#dc2626", "#ffeaea")),  # stop: red
}
STYLE = """text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;fill:#172033}
.t{font-size:21px;font-weight:700}.l{font-size:19px;font-weight:600}.n{font-size:15px;fill:#4b5a72}.k{font-size:15px;font-weight:600}.w{fill:#fff}.c{font-size:16px;font-weight:600}.b{font-size:15px;font-weight:700}
.flow{stroke-dasharray:3 11;stroke-linecap:round;animation:f 1.4s linear infinite}
@keyframes f{to{stroke-dashoffset:-28}}@media(prefers-reduced-motion:reduce){.flow{animation:none}}"""
DEFS = """<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ffffff"/><stop offset="1" stop-color="#eef4ff"/></linearGradient>
<linearGradient id="hot" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#2563eb"/><stop offset="1" stop-color="#7c3aed"/></linearGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#7c93bd" opacity=".22"/></pattern>
</defs>"""


def fits(kind, text, name):
    if len(text) > LIMITS[kind]:
        sys.exit(f"{name}: {kind} '{text}' is {len(text)} characters. The limit is {LIMITS[kind]}, so it reads on a phone.")
    return escape(text)


def lines(kind, text, name):
    text = [text] if isinstance(text, str) else text
    if len(text) > 2:
        sys.exit(f"{name}: a {kind} can have two lines at most")
    return [fits(kind, line, name) for line in text if line]


def icon(name, x, y, color="#fff", size=26):
    return (
        f'<path transform="translate({x - size / 2} {y - size / 2}) scale({size / 24:.3f})" d="{ICONS[name]}" fill="none" '
        f'stroke="{color}" stroke-width="1.900" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def wire(path, hot=False):
    color = "#5b4bea" if hot else "#7b8dab"
    return (
        f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2" opacity=".35"/>'
        f'<path class="flow" d="{path}" fill="none" stroke="{color}" stroke-width="3.500"/>'
    )


def tip(x, y, color="#7b8dab"):
    return f'<path d="M{x - 7} {y - 9}L{x} {y}L{x + 7} {y - 9}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


def badge(number, x, y, color):
    return (
        f'<circle cx="{x + 9}" cy="{y + 9}" r="13" fill="#fff" stroke="{color}" stroke-width="2"/>'
        f'<text class="b" x="{x + 9}" y="{y + 14.5}" text-anchor="middle">{number}</text>'
    )


def pill(text, x, y, hot=False):
    if not text:
        return ""
    w = len(text) * 8.400 + 28
    fill, edge = ("url(#hot)", "none") if hot else ("#ffffff", "#b9c6dc")
    return (
        f'<rect x="{x - w / 2:.1f}" y="{y - 14}" width="{w:.1f}" height="28" rx="14" fill="{fill}" stroke="{edge}"/>'
        f'<text class="k{" w" if hot else ""}" x="{x}" y="{y + 5}" text-anchor="middle">{text}</text>'
    )


def diagram(spec, name):
    steps, links, fork = spec["steps"], spec.get("links", []), spec.get("fork", [])
    if not 1 <= len(steps) or len(steps) + len(fork) > 5 or len(fork) not in (0, 2):
        sys.exit(f"{name}: use at most 5 boxes, and either no fork or two endings")
    if len(links) != len(steps) - 1:
        sys.exit(f"{name}: needs one link between each pair of steps (an empty string for no label)")
    mid, top = W / 2, 70
    title, caption = fits("title", spec["title"], name), lines("caption", spec.get("caption", ""), name)
    zone = spec.get("zone")
    wires, boxes, zone_top = [], [], None
    y = top
    for i, step in enumerate(steps):
        if zone and zone["from"] == i:
            zone_top = y
            boxes.append(f'<text class="k" x="{LEFT}" y="{y + 25}">{fits("zone", zone["label"], name)}</text>')
            y += 40
            if i:
                wires.append(wire(f"M{mid} {zone_top - 4}V{y - 3}", spec.get("highlight") == i - 1))
                wires.append(tip(mid, y - 2, "#5b4bea" if spec.get("highlight") == i - 1 else "#7b8dab"))
        notes = lines("note", step.get("note", ""), name)
        tall = 90 if len(notes) == 2 else 78
        strong, tint = HUES[step["icon"]]
        boxes.append(f'<rect x="{LEFT}" y="{y}" width="{W - 2 * LEFT}" height="{tall}" rx="16" fill="{tint}" stroke="{strong}" stroke-width="1.500"/>')
        boxes.append(f'<circle cx="{LEFT + 38}" cy="{y + tall / 2}" r="22" fill="{strong}"/>{icon(step["icon"], LEFT + 38, y + tall / 2)}')
        boxes.append(f'<text class="l" x="{LEFT + 74}" y="{y + (30 if len(notes) == 2 else 35 if notes else 46)}">{fits("label", step["label"], name)}</text>')
        boxes.append(badge(i + 1, LEFT, y, strong))
        for n, note in enumerate(notes):
            boxes.append(f'<text class="n" x="{LEFT + 74}" y="{y + (52 if len(notes) == 2 else 57) + n * 21}">{note}</text>')
        y += tall
        if i < len(steps) - 1:
            hot = spec.get("highlight") == i
            into = bool(zone and zone["from"] == i + 1)
            wires.append(wire(f"M{mid} {y}V{y + GAP - 3}", hot))
            if not into:
                wires.append(tip(mid, y + GAP - 2, "#5b4bea" if hot else "#7b8dab"))
            boxes.append(pill(fits("link", links[i], name), mid, y + GAP / 2 - 3, hot))
            y += GAP
    if fork:
        start = y
        half = (W - 2 * LEFT - 16) / 2
        for side, end in enumerate(fork):
            good = end["good"]
            edge, tint = HUES["check" if good else "cross"]
            x = LEFT + side * (half + 16)
            cx, box = x + half / 2, y + 74
            wires.append(wire(f"M{mid} {y}V{y + 20}Q{mid} {y + 30} {mid + (10 if side else -10)} {y + 30}H{cx - (10 if side else -10)}Q{cx} {y + 30} {cx} {y + 40}V{box - 3}"))
            wires.append(tip(cx, box - 2))
            boxes.append(pill("Yes" if good else "No", cx, y + 46))
            boxes.append(f'<rect x="{x}" y="{box}" width="{half}" height="112" rx="16" fill="{tint}" stroke="{edge}" stroke-width="1.500"/>')
            boxes.append(f'<circle cx="{cx}" cy="{box + 32}" r="18" fill="{edge}"/>{icon("check" if good else "cross", cx, box + 32, size=24)}')
            boxes.append(badge(len(steps) + side + 1, x, box, edge))
            boxes.append(f'<text class="l" x="{cx}" y="{box + 74}" text-anchor="middle">{fits("fork label", end["label"], name)}</text>')
            boxes.append(f'<text class="n" x="{cx}" y="{box + 96}" text-anchor="middle">{fits("fork note", end.get("note", ""), name)}</text>')
        y = start + 74 + 112
    frame = ""
    if zone_top is not None:
        y += 14
        frame = f'<rect x="{LEFT - 16}" y="{zone_top}" width="{W - 2 * LEFT + 32}" height="{y - zone_top}" rx="20" fill="#172033" fill-opacity=".045" stroke="#4b5a72" stroke-width="1.500" stroke-dasharray="6 5"/>'
    for n, line in enumerate(caption):
        boxes.append(f'<text class="c" x="{mid}" y="{y + 34 + n * 21}" text-anchor="middle">{line}</text>')
    height = y + (34 + len(caption) * 21 if caption else 28)
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{title}">',
            f"<style>{STYLE}</style>{DEFS}",
            f'<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="22" fill="url(#bg)" stroke="#c9d6ec"/>',
            f'<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="22" fill="url(#dots)"/>',
            f'<text class="t" x="{mid}" y="44" text-anchor="middle">{title}</text>',
            frame, *wires, *boxes, "</svg>\n",
        ]
    )


def system(spec, name):
    """A map of a whole system: boxes placed by hand, joined by numbered arrows."""
    height, colors = spec["height"], {"view": "#2563eb", "collect": "#c2570c"}
    parts = []
    x, y, w, h = spec["zone"]["at"]
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#172033" fill-opacity=".045" stroke="#4b5a72" stroke-width="1.500" stroke-dasharray="6 5"/>')
    parts.append(f'<text class="k" x="{x + w / 2}" y="{y + h - 13}" text-anchor="middle">{escape(spec["zone"]["label"])}</text>')
    for head in spec["headings"]:
        parts.append(f'<rect x="{head["x"] - 78}" y="66" width="156" height="28" rx="14" fill="{colors[head["lane"]]}"/>')
        parts.append(f'<text class="k w" x="{head["x"]}" y="85" text-anchor="middle">{escape(head["label"])}</text>')
    for box in spec["boxes"]:
        x, y, w, h = box["at"]
        strong, tint = HUES[box["icon"]]
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{tint}" stroke="{strong}" stroke-width="1.500"/>')
        parts.append(f'<circle cx="{x + 26}" cy="{y + 25}" r="15" fill="{strong}"/>{icon(box["icon"], x + 26, y + 25, size=18)}')
        parts.append(f'<text x="{x + 49}" y="{y + 31}" style="font-size:16px;font-weight:600">{escape(box["label"])}</text>')
        for n, note in enumerate(box["note"]):
            parts.append(f'<text class="n" x="{x + 13}" y="{y + 59 + n * 20}" style="font-size:14px">{escape(note)}</text>')
    for number, link in enumerate(spec["wires"], 1):
        points, color = link["points"], colors[link["lane"]]
        path = "M" + "L".join(f"{px} {py}" for px, py in points)
        (px, py), (ex, ey) = points[-2:]
        turn = 0 if ey > py else 180 if ey < py else 90 if ex < px else -90
        parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" opacity=".35"/>')
        parts.append(f'<path class="flow" d="{path}" fill="none" stroke="{color}" stroke-width="3.500"/>')
        parts.append(f'<g transform="translate({ex} {ey}) rotate({turn})">{tip(0, -1, color)}</g>')
        bx, by = link["number_at"]
        parts.append(f'<circle cx="{bx}" cy="{by}" r="13" fill="{color}" stroke="#fff" stroke-width="2"/><text class="b w" x="{bx}" y="{by + 5.500}" text-anchor="middle">{number}</text>')
    for n, line in enumerate(lines("caption", spec["caption"], name)):
        parts.append(f'<text class="c" x="{W / 2}" y="{height - 42 + n * 21}" text-anchor="middle">{line}</text>')
    title = fits("title", spec["title"], name)
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{title}">',
            f"<style>{STYLE}</style>{DEFS}",
            f'<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="22" fill="url(#bg)" stroke="#c9d6ec"/>',
            f'<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="22" fill="url(#dots)"/>',
            f'<text class="t" x="{W / 2}" y="44" text-anchor="middle">{title}</text>', *parts, "</svg>\n",
        ]
    )


def main():
    for path in sorted((ROOT / "diagrams").glob("*.json")):
        spec = json.loads(path.read_text())
        path.with_suffix(".svg").write_text((system if "wires" in spec else diagram)(spec, path.name))
        print(f"drew {path.with_suffix('.svg').name}")


if __name__ == "__main__":
    main()
