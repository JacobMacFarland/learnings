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
STYLE = """text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;fill:#f4f0ff}
.t{font-size:21px;font-weight:700}.l{font-size:19px;font-weight:600}.n{font-size:15px;fill:#b9aee0}.k{font-size:15px;font-weight:600}
.flow{stroke-dasharray:3 11;stroke-linecap:round;animation:f 1.4s linear infinite}
@keyframes f{to{stroke-dashoffset:-28}}@media(prefers-reduced-motion:reduce){.flow{animation:none}}"""
DEFS = """<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#241849"/><stop offset="1" stop-color="#0d0920"/></linearGradient>
<linearGradient id="box" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#3a2a73"/><stop offset="1" stop-color="#241a4a"/></linearGradient>
<linearGradient id="hot" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#8b5cf6"/><stop offset="1" stop-color="#c04be8"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#8b5cf6" stop-opacity=".5"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#a78bfa" opacity=".18"/></pattern>
</defs>"""


def fits(kind, text, name):
    if len(text) > LIMITS[kind]:
        sys.exit(f"{name}: {kind} '{text}' is {len(text)} characters. The limit is {LIMITS[kind]}, so it reads on a phone.")
    return escape(text)


def icon(name, x, y, color="#d9ccff", size=26):
    return (
        f'<path transform="translate({x - size / 2} {y - size / 2}) scale({size / 24:.3f})" d="{ICONS[name]}" fill="none" '
        f'stroke="{color}" stroke-width="1.900" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def wire(path, hot=False):
    color = "#e29bff" if hot else "#a78bfa"
    return (
        f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2" opacity=".35"/>'
        f'<path class="flow" d="{path}" fill="none" stroke="{color}" stroke-width="3.500"/>'
    )


def tip(x, y, color="#a78bfa"):
    return f'<path d="M{x - 7} {y - 9}L{x} {y}L{x + 7} {y - 9}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


def pill(text, x, y, hot=False):
    if not text:
        return ""
    w = len(text) * 8.400 + 28
    fill, edge = ("url(#hot)", "#e9c4ff") if hot else ("#1a1238", "#6d55b8")
    return (
        f'<rect x="{x - w / 2:.1f}" y="{y - 14}" width="{w:.1f}" height="28" rx="14" fill="{fill}" stroke="{edge}"/>'
        f'<text class="k" x="{x}" y="{y + 5}" text-anchor="middle">{text}</text>'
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
        boxes.append(f'<rect x="{LEFT}" y="{y}" width="{W - 2 * LEFT}" height="{STEP_H}" rx="16" fill="url(#box)" stroke="#8b72e0" stroke-opacity=".7"/>')
        boxes.append(f'<circle cx="{LEFT + 38}" cy="{middle}" r="22" fill="#8b5cf6" fill-opacity=".28"/>{icon(step["icon"], LEFT + 38, middle)}')
        boxes.append(f'<text class="l" x="{LEFT + 74}" y="{middle + (-4 if note else 7)}">{label}</text>')
        if note:
            boxes.append(f'<text class="n" x="{LEFT + 74}" y="{middle + 18}">{note}</text>')
        y += STEP_H
        if i < len(steps) - 1:
            hot = spec.get("highlight") == i
            wires.append(wire(f"M{mid} {y}V{y + GAP - 3}", hot))
            wires.append(tip(mid, y + GAP - 2, "#e29bff" if hot else "#a78bfa"))
            boxes.append(pill(fits("link", links[i], name), mid, y + GAP / 2 - 3, hot))
            y += GAP
    if fork:
        half = (W - 2 * LEFT - 16) / 2
        for side, end in enumerate(fork):
            good = end["good"]
            edge, tint = ("#4ade80", "#12382f") if good else ("#fb7185", "#431b35")
            x = LEFT + side * (half + 16)
            cx, box = x + half / 2, y + 74
            wires.append(wire(f"M{mid} {y}V{y + 20}Q{mid} {y + 30} {mid + (10 if side else -10)} {y + 30}H{cx - (10 if side else -10)}Q{cx} {y + 30} {cx} {y + 40}V{box - 3}"))
            wires.append(tip(cx, box - 2))
            boxes.append(pill("Yes" if good else "No", cx, y + 46))
            boxes.append(f'<rect x="{x}" y="{box}" width="{half}" height="112" rx="16" fill="{tint}" stroke="{edge}" stroke-opacity=".8"/>')
            boxes.append(f'<circle cx="{cx}" cy="{box + 32}" r="18" fill="{edge}" fill-opacity=".2"/>{icon("check" if good else "cross", cx, box + 32, edge, 24)}')
            boxes.append(f'<text class="l" x="{cx}" y="{box + 74}" text-anchor="middle">{fits("fork label", end["label"], name)}</text>')
            boxes.append(f'<text class="n" x="{cx}" y="{box + 96}" text-anchor="middle">{fits("fork note", end.get("note", ""), name)}</text>')
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{title}">',
            f"<style>{STYLE}</style>{DEFS}",
            f'<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="22" fill="url(#bg)" stroke="#6d55b8" stroke-opacity=".6"/>',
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
            (112, "#a78bfa", 2, "2 12", 0.7, 360, 90), (92, "#8b5cf6", 7, "150 60 40 45", 0.9, -360, 70),
            (72, "#e29bff", 2.5, "90 40", 0.8, 360, 50), (54, "#6d55b8", 10, "4 7", 0.9, -360, 80),
        )
    )
    stars = "".join(
        f'<circle cx="{(i * 197 + 40) % w}" cy="{(i * 89 + 23) % h}" r="{1 + i % 3 * 0.5}" fill="#d9ccff" opacity="{0.2 + i % 4 * 0.12:.2f}"/>'
        for i in range(34)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Learnings: one idea, one diagram">
<style>{STYLE}</style>{DEFS}
<clipPath id="clip"><rect width="{w}" height="{h}" rx="26"/></clipPath><g clip-path="url(#clip)">
<rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#dots)"/>{stars}
<circle cx="{cx}" cy="{cy}" r="210" fill="url(#glow)"/>{rings}
<circle cx="{cx}" cy="{cy}" r="36" fill="#8b5cf6" fill-opacity=".35"/>
<path transform="translate({cx - 27} {cy - 27}) scale(2.250)" d="M9 18h6M10 21h4M8.500 15c-1.700-1.200-2.700-3-2.700-5a6.200 6.200 0 0 1 12.400 0c0 2-1 3.800-2.700 5z" fill="none" stroke="#fff" stroke-width="1.500" stroke-linecap="round" stroke-linejoin="round"/>
<text x="54" y="146" style="font-size:88px;font-weight:800;letter-spacing:-3px">Learnings</text>
<rect x="58" y="170" width="86" height="6" rx="3" fill="url(#hot)"/>
<text x="56" y="222" style="font-size:33px;fill:#cfc3f5">One idea. One diagram.</text></g></svg>
"""


def main():
    for path in sorted((ROOT / "diagrams").glob("*.json")):
        path.with_suffix(".svg").write_text(diagram(json.loads(path.read_text()), path.name))
        print(f"drew {path.with_suffix('.svg').name}")
    (ROOT / "assets/header.svg").write_text(header())


if __name__ == "__main__":
    main()
