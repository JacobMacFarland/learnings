#!/usr/bin/env python3
"""Rebuild the generated parts of README.md.

    scripts/update.py            newest learning and the index
    scripts/update.py --visits   also fetch GitHub's visitor counts (needs `gh` with push access)

GitHub keeps visitor counts for 14 days. visits/daily.csv keeps them for good.
"""

import csv
import json
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "JacobSDE/learnings"
DAILY = ROOT / "visits/daily.csv"
PAGE = re.compile(r"(\d{4}-\d\d-\d\d)-[a-z0-9-]+\.md")
THEMES = {
    "light": {"bar": "#6a4ce2", "text": "#191919", "muted": "#666666", "grid": "#e4e4e4", "bg": "#ffffff"},
    "dark": {"bar": "#9887ef", "text": "#efefef", "muted": "#9c9c9c", "grid": "#383838", "bg": "#191919"},
}


def pages():
    """Every learning, newest first."""
    found = []
    for path in (ROOT / "learnings").glob("*/*.md"):
        match = PAGE.fullmatch(path.name)
        if not match:
            sys.exit(f"{path.relative_to(ROOT)}: name it YYYY-MM-DD-short-name.md")
        text = path.read_text()
        title = re.match(r"# (.+)\n", text)
        diagram = re.search(r"```mermaid\n.*?\n```", text, re.S)
        summary = re.search(r"^> (.+)$", text, re.M)
        if not (title and diagram and summary):
            sys.exit(f"{path.relative_to(ROOT)}: needs a '# title', a '> one-line summary' and a mermaid diagram")
        found.append(
            {
                "date": match[1],
                "topic": path.parent.name,
                "path": path.relative_to(ROOT).as_posix(),
                "title": title[1],
                "summary": summary[1],
                "diagram": diagram[0],
            }
        )
    return sorted(sorted(found, key=lambda p: p["title"]), key=lambda p: p["date"], reverse=True)


def fill(readme, name, body):
    pattern = re.compile(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
    if not pattern.search(readme):
        sys.exit(f"README.md is missing its {name} markers")
    return pattern.sub(lambda m: f"{m[1]}{body}\n{m[2]}", readme)


def gh(path):
    return json.loads(subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout)


def fetch_visits():
    """Merge GitHub's last 14 days into the saved history. Returns the 14-day unique visitor count."""
    created = gh(f"repos/{REPO}")["created_at"][:10]
    recent = gh(f"repos/{REPO}/traffic/views?per=day")
    saved = {}
    if DAILY.exists():
        with DAILY.open() as f:
            saved = {r["date"]: (int(r["views"]), int(r["visitors"])) for r in csv.DictReader(f)}
    for day in recent["views"]:
        when = day["timestamp"][:10]
        if when >= created:
            # A day's counts only grow while it's in progress, so the larger number is the later one.
            old = saved.get(when, (0, 0))
            saved[when] = (max(old[0], day["count"]), max(old[1], day["uniques"]))
    with DAILY.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["date", "views", "visitors"])
        out.writerows((d, *saved[d]) for d in sorted(saved))
    return saved, recent["uniques"]


def nice_top(value):
    for step in (4, 8, 12, 20, 40, 60, 80, 100):
        if value <= step:
            return step
    size = 10 ** (len(str(value)) - 1)
    return next(size * m for m in (2, 4, 6, 8, 10) if value <= size * m)


def chart(saved, colors):
    """Unique visitors a day, for the last 30 days."""
    width, height, left, right, top, bottom = 760, 220, 44, 16, 46, 30
    last = date.fromisoformat(max(saved))
    days = [(last - timedelta(days=i)).isoformat() for i in range(29, -1, -1)]
    peak = max(saved.get(d, (0, 0))[1] for d in days)
    ceiling = nice_top(peak)
    slot = (width - left - right) / len(days)
    base, tall = height - bottom, height - bottom - top
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Unique visitors a day, last 30 days. Highest: {peak}." '
        'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" font-size="12">',
        f'<rect width="{width}" height="{height}" rx="8" fill="{colors["bg"]}"/>',
        f'<text x="16" y="26" font-size="14" font-weight="600" fill="{colors["text"]}">Unique visitors a day</text>',
    ]
    for value in (0, ceiling // 2, ceiling):
        y = base - tall * value / ceiling
        s.append(f'<line x1="{left}" x2="{width - right}" y1="{y:.1f}" y2="{y:.1f}" stroke="{colors["grid"]}"/>')
        s.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" fill="{colors["muted"]}">{value:,}</text>')
    labelled = False
    for i, day in enumerate(days):
        middle = left + slot * (i + 0.5)
        visitors = saved.get(day, (0, 0))[1]
        if visitors:
            h = tall * visitors / ceiling
            w, r = 14, min(4, h)
            x, y = middle - w / 2, base - h
            s.append(
                f'<path fill="{colors["bar"]}" d="M{x:.1f} {base}V{y + r:.1f}q0 {-r:.1f} {r:.1f} {-r:.1f}'
                f'h{w - 2 * r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}V{base}z"/>'
            )
            if visitors == peak and not labelled:
                labelled = True
                s.append(f'<text x="{middle:.1f}" y="{y - 6:.1f}" text-anchor="middle" fill="{colors["text"]}" stroke="{colors["bg"]}" stroke-width="4" paint-order="stroke">{peak:,}</text>')
        if (len(days) - 1 - i) % 7 == 0:
            when = date.fromisoformat(day)
            s.append(f'<text x="{middle:.1f}" y="{height - 10}" text-anchor="middle" fill="{colors["muted"]}">{when:%b} {when.day}</text>')
    if not peak:
        s.append(f'<text x="{width / 2}" y="{top + tall / 2 - 12}" text-anchor="middle" fill="{colors["muted"]}">No visitors counted yet</text>')
    return "\n".join([*s, "</svg>"]) + "\n"


def visits_block(saved, recent):
    views = sum(v for v, _ in saved.values())
    return f"""<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visits/chart-dark.svg">
  <img alt="Unique visitors a day over the last 30 days" src="visits/chart-light.svg">
</picture>

**{recent:,}** unique visitors in the last 14 days · **{views:,}** page views since {min(saved)} · updated {max(saved)} (UTC)

[Every day's numbers](visits/daily.csv)"""


def main():
    readme = (ROOT / "README.md").read_text()
    every = pages()
    newest = every[0]
    readme = fill(
        readme,
        "newest",
        f"### [{newest['title']}]({newest['path']})\n\n{newest['summary']}\n\n{newest['diagram']}",
    )
    index = []
    for topic in sorted({p["topic"] for p in every}):
        index.append(f"### {topic.replace('-', ' ').capitalize()}\n")
        index += [f"- [{p['title']}]({p['path']}) · {p['date']}" for p in every if p["topic"] == topic]
        index.append("")
    readme = fill(readme, "index", "\n".join(index).rstrip())
    if "--visits" in sys.argv:
        saved, recent = fetch_visits()
        for name, colors in THEMES.items():
            (ROOT / f"visits/chart-{name}.svg").write_text(chart(saved, colors))
        readme = fill(readme, "visits", visits_block(saved, recent))
    (ROOT / "README.md").write_text(readme)


if __name__ == "__main__":
    main()
