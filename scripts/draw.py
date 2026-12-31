#!/usr/bin/env python3
"""Draw diagrams/<name>.svg from each diagrams/<name>.json, plus the header picture.

{
  "title": "Short title",
  "steps": [{"icon": "user", "label": "Visitor", "note": "optional small text"}, ...],
  "links": ["label on the arrow after each step, or an empty string", ...],
  "highlight": 0,                       optional: the link that matters most
  "fork": [{"label": "...", "note": "...", "good": true}, {...}]   optional: two endings, side by side
}

Pictures are 420 wide, so text stays readable on a phone. Long text is refused rather than shrunk.
"""

import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, LEFT, STEP_H, GAP = 420, 32, 68, 62
LIMITS = {"title": 34, "label": 22, "note": 32, "link": 24, "fork label": 14, "fork note": 20}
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
.t{font-size:21px;font-weight:700}.l{font-size:19px;font-weight:600}.n{font-size:15px;fill:#4b5a72}.k{font-size:15px;font-weight:600}.w{fill:#fff}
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
    mid, top = W / 2, 74
    height = top + len(steps) * STEP_H + (len(steps) - 1) * GAP + (74 + 112 if fork else 0) + 30
    title = fits("title", spec["title"], name)
    wires, boxes = [], []
    y = top
    for i, step in enumerate(steps):
        label = fits("label", step["label"], name)
        note = fits("note", step.get("note", ""), name)
        middle = y + STEP_H / 2
        strong, tint = HUES[step["icon"]]
        boxes.append(f'<rect x="{LEFT}" y="{y}" width="{W - 2 * LEFT}" height="{STEP_H}" rx="16" fill="{tint}" stroke="{strong}" stroke-width="1.500"/>')
        boxes.append(f'<circle cx="{LEFT + 38}" cy="{middle}" r="22" fill="{strong}"/>{icon(step["icon"], LEFT + 38, middle)}')
        boxes.append(f'<text class="l" x="{LEFT + 74}" y="{middle + (-4 if note else 7)}">{label}</text>')
        if note:
            boxes.append(f'<text class="n" x="{LEFT + 74}" y="{middle + 18}">{note}</text>')
        y += STEP_H
        if i < len(steps) - 1:
            hot = spec.get("highlight") == i
            wires.append(wire(f"M{mid} {y}V{y + GAP - 3}", hot))
            wires.append(tip(mid, y + GAP - 2, "#5b4bea" if hot else "#7b8dab"))
            boxes.append(pill(fits("link", links[i], name), mid, y + GAP / 2 - 3, hot))
            y += GAP
    if fork:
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
            boxes.append(f'<text class="l" x="{cx}" y="{box + 74}" text-anchor="middle">{fits("fork label", end["label"], name)}</text>')
            boxes.append(f'<text class="n" x="{cx}" y="{box + 96}" text-anchor="middle">{fits("fork note", end.get("note", ""), name)}</text>')
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{title}">',
            f"<style>{STYLE}</style>{DEFS}",
            f'<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="22" fill="url(#bg)" stroke="#c9d6ec"/>',
            f'<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="22" fill="url(#dots)"/>',
            f'<text class="t" x="{mid}" y="44" text-anchor="middle">{title}</text>',
            *wires, *boxes, "</svg>\n",
        ]
    )


def header():
    w, h, cx, cy = 900, 280, 690, 140
    rings = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{dash}" stroke-linecap="round" opacity="{o}">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{turn} {cx} {cy}" dur="{s}s" repeatCount="indefinite"/></circle>'
        for r, c, sw, dash, o, turn, s in (
            (112, "#7c93bd", 2, "2 12", 0.7, 360, 90), (92, "#2563eb", 8, "230 60 150 138", 0.9, -360, 70),
            (72, "#16a34a", 6, "90 40", 0.8, 360, 50), (54, "#f59e0b", 9, "4 7", 0.9, -360, 80),
        )
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Learnings: one idea, one diagram">
<style>{STYLE}</style>{DEFS}
<clipPath id="clip"><rect width="{w}" height="{h}" rx="26"/></clipPath><g clip-path="url(#clip)">
<rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#dots)"/>
{rings}
<circle cx="{cx}" cy="{cy}" r="36" fill="#ef4444"/>
<path transform="translate({cx - 27} {cy - 27}) scale(2.250)" d="M9 18h6M10 21h4M8.500 15c-1.700-1.200-2.700-3-2.700-5a6.200 6.200 0 0 1 12.400 0c0 2-1 3.800-2.700 5z" fill="none" stroke="#fff" stroke-width="1.500" stroke-linecap="round" stroke-linejoin="round"/>
<text x="54" y="146" style="font-size:88px;font-weight:800;letter-spacing:-3px">Learnings</text>
{"".join(f'<rect x="{58 + i * 40}" y="170" width="32" height="6" rx="3" fill="{c}"/>' for i, c in enumerate(("#2563eb", "#7c3aed", "#ef4444", "#f59e0b", "#16a34a")))}
<text x="56" y="222" style="font-size:33px;fill:#4b5a72">One idea. One diagram.</text></g><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="25" fill="none" stroke="#c9d6ec"/></svg>
"""


def main():
    for path in sorted((ROOT / "diagrams").glob("*.json")):
        path.with_suffix(".svg").write_text(diagram(json.loads(path.read_text()), path.name))
        print(f"drew {path.with_suffix('.svg').name}")
    (ROOT / "assets/header.svg").write_text(header())


if __name__ == "__main__":
    main()
