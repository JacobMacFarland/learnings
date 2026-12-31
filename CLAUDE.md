# Notes for Claude

This repository is public. Push straight to `main`, with no pull request.

## Never publish private details

- Use general ideas with made-up examples. No real web addresses, names, gamertags, emails, file paths, ports, account or app IDs, tokens, or details of the owner's projects or machines.
- Don't read the owner's other repositories or conversations for material.
- Never write a real private value into a file here, even in a check or an ignore list.
- `scripts/check_private.py` must pass before every push, but it only catches common shapes. Read the page as well.

## Daily page

**Never commit or push a learning until the owner says yes to that one.** Silence isn't a yes, and a yes covers only the page they were shown.

### Draft it

1. Pull `main`. Take the top idea in `IDEAS.md` that hasn't been offered yet. Prefer ideas like the ones the owner has kept, and avoid ones like those they turned down.
2. Write `learnings/<topic>/YYYY-MM-DD-short-name.md` without committing it. Reuse a topic folder when one fits. Copy the shape of an existing page: `# title`, a one-line `> summary`, one Mermaid diagram, a short explanation, and a link to official documentation. Lead with something surprising or useful, not background. Keep it under about 400 words, in plain words. Never invent personal stories.
3. Check the facts and confirm that the link exists with a web search, because documentation sites may be blocked. A new official site has to be added to `PUBLIC_DOCS` in `scripts/check_private.py`.
4. Run `scripts/check_diagrams.sh <temporary folder> <new page>` and look at the diagram, then `scripts/check_private.py`.
5. Show the owner the whole page and its diagram, and ask whether to save it.

### After they answer

- **Yes:** remove the idea from `IDEAS.md`, run `scripts/update.py` to rebuild the README (don't edit between its markers by hand), run `scripts/check_private.py`, then commit and push to `main`.
- **Changes:** make them and show it again.
- **No:** delete the draft and remove the idea from `IDEAS.md`. Offer another if they want one.

If fewer than 5 ideas are left, add some that aren't covered yet.
