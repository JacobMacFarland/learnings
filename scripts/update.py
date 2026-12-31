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
    (ROOT / "README.md").write_text(readme)


if __name__ == "__main__":
    main()
