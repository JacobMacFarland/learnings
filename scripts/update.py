#!/usr/bin/env python3
"""Rebuild the generated parts of README.md: the newest learning and the index."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = re.compile(r"(\d{4}-\d\d-\d\d)-[a-z0-9-]+\.md")


def pages():
    """Every learning, newest first."""
    found = []
    for path in (ROOT / "learnings").glob("*/*.md"):
        match = PAGE.fullmatch(path.name)
        if not match:
            sys.exit(f"{path.relative_to(ROOT)}: name it YYYY-MM-DD-short-name.md")
        text = path.read_text()
        title = re.match(r"# (.+)\n", text)
        diagram = re.search(rf'<img src="\.\./\.\./(diagrams/{re.escape(path.stem)}\.svg)" width="420" alt="([^"]+)">', text)
        summary = re.search(r"^> (.+)$", text, re.M)
        if not (title and diagram and summary and (ROOT / diagram[1]).exists()):
            sys.exit(f"{path.relative_to(ROOT)}: needs a '# title', a '> one-line summary' and its diagram")
        found.append(
            {
                "date": match[1],
                "topic": path.parent.name,
                "path": path.relative_to(ROOT).as_posix(),
                "title": title[1],
                "summary": summary[1],
                "diagram": f'<img src="{diagram[1]}" width="420" alt="{diagram[2]}">',
            }
        )
    return sorted(sorted(found, key=lambda p: p["title"]), key=lambda p: p["date"], reverse=True)


def fill(readme, name, body):
    pattern = re.compile(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
    if not pattern.search(readme):
        sys.exit(f"README.md is missing its {name} markers")
    return pattern.sub(lambda m: f"{m[1]}{body}\n{m[2]}", readme)


def main():
    readme = (ROOT / "README.md").read_text()
    every = pages()
    newest = every[0]
    readme = fill(
        readme,
        "newest",
        f"""<h3 align="center"><a href="{newest['path']}">{newest['title']}</a></h3>
<p align="center"><a href="{newest['path']}">{newest['diagram']}</a></p>
<p align="center">{newest['summary']}</p>""",
    )
    index = []
    for topic in sorted({p["topic"] for p in every}):
        index.append(f"### {topic.replace('-', ' ').capitalize()}\n")
        index += [f"- **[{p['title']}]({p['path']})**<br>{p['summary']}" for p in every if p["topic"] == topic]
        index.append("")
    readme = fill(readme, "index", "\n".join(index).rstrip())
    (ROOT / "README.md").write_text(readme)


if __name__ == "__main__":
    main()
