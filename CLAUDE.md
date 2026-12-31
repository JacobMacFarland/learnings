# Notes for Claude

This repository is public. Push straight to `main`, with no pull request.

## Never publish private details

- Use general ideas with made-up examples. No real web addresses, names, gamertags, emails, file paths, ports, account or app IDs, tokens, or details of the owner's projects or machines.
- Don't read the owner's other repositories or conversations for material.
- Never write a real private value into a file here, even in a check or an ignore list.
- `scripts/check_private.py` must pass before every push, but it only catches common shapes. Read the page as well.

## Daily page

1. Pull `main`. If a page dated today (UTC) exists, don't write another. Still do steps 4 to 6.
2. Take the top idea in `IDEAS.md` and remove it. If fewer than 5 are left, add some that aren't covered yet.
3. Write `learnings/<topic>/YYYY-MM-DD-short-name.md`. Reuse a topic folder when one fits. Copy the shape of an existing page: `# title`, a one-line `> summary`, one Mermaid diagram, a short explanation, and a link to official documentation. Check the facts and confirm that the link exists with a web search, because documentation sites may be blocked. A new official site has to be added to `PUBLIC_DOCS` in `scripts/check_private.py`. Keep it under about 400 words, in plain words. Never invent personal stories.
4. Run `scripts/update.py --visits`. It rebuilds the README. Don't edit between its markers by hand.
5. Run `scripts/check_diagrams.sh <temporary folder> <new page>` and look at the new diagram, then `scripts/check_private.py`.
6. Commit and push to `main`. If a check fails and can't be fixed, don't push the page. Say what went wrong.

`visits/daily.csv` can't be downloaded again. Never delete or rebuild it.
