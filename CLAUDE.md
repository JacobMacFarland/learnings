# Notes for Claude

This repository is public, and that includes its branches and pull requests.

## Making changes

- Never push to `main`. Try things locally first and show the owner pictures in chat, so rough versions never reach the repository.
- When it looks right, push a branch and open a pull request.
- Leave the pull request for the owner to approve. The exception is a learning they already said yes to: merge that one once its checks pass, if nothing else is in it.

## Never publish private details

- Use general ideas with made-up examples. No real web addresses, names, gamertags, emails, file paths, ports, account or app IDs, tokens, or details of the owner's projects or machines.
- Don't read the owner's other repositories or conversations for material.
- Never write a real private value into a file here, even in a check or an ignore list.
- `scripts/check_private.py` must pass before every push, but it only catches common shapes. Read the page as well.

## Daily page

**Never commit or push a learning, even to a branch, until the owner says yes to that one.** Silence isn't a yes, and a yes covers only the page they were shown.

### Draft it

1. Pull `main` and start a branch. Take the top idea in `IDEAS.md` that hasn't been offered yet. Prefer ideas like the ones the owner has kept, and avoid ones like those they turned down.
2. Write `learnings/<topic>/YYYY-MM-DD-short-name.md` without committing it. Reuse a topic folder when one fits. Copy the shape of an existing page: `# title`, a one-line `> summary`, one diagram, a short explanation, and a link to official documentation. Lead with something surprising or useful, not background. Keep it under about 400 words, in plain words. Never invent personal stories.
3. Check the facts and confirm that the link exists with a web search, because documentation sites may be blocked. A new official site has to be added to `PUBLIC_DOCS` in `scripts/check_private.py`.
4. Write `diagrams/<same name as the page>.json` and run `scripts/draw.py`. Then run `node scripts/preview.js <temporary folder> <new diagram.svg>`, look at the picture, and run `scripts/check_private.py`.
5. Show the owner the whole page and the diagram as a picture, and ask whether to save it.

### Wording

Write the way you'd explain it to a friend who's learning this.

- Say "you" and "your app", use contractions, and explain any jargon in a few words.
- The title and summary have to make sense to someone who's never heard the terms. The summary is one sentence of at most 120 characters, saying what the reader gets out of it.
- The README only lists links, newest first, with the date added and that summary. Diagrams stay on the pages.
- Say who does what: "the tunnel makes the call", not "the connection is initiated".
- Make each point once. Leave out slogans, summaries, and bold labels on every bullet.
- Keep facts, code and warnings exact. Simpler never means less correct.
- If the `humanize-writing` skill is available, run the draft through it before showing it.

### Diagrams

The owner wants diagrams that look polished and are easy to read at a glance, including on a phone.

- One idea in 3 to 5 boxes, top to bottom. Details belong in the text or a table.
- Short, plain labels. `scripts/draw.py` refuses text that's too long: shorten it rather than raising a limit.
- Use `highlight` for the one link the page is about.
- Keep the light, colorful style that `scripts/draw.py` draws. Color has a meaning there (people blue, internet purple, connections orange, apps green, data teal, security gold, stop red), so pick the icon that says what the box is. If an idea needs another shape, add it there in the same style and size.

### After they answer

- **Yes:** remove the idea from `IDEAS.md`, run `scripts/update.py` to rebuild the README (don't edit between its markers by hand), run `scripts/check_private.py`, then commit, push the branch, open a pull request and merge it.
- **Changes:** make them and show it again.
- **No:** delete the draft and its diagram, and remove the idea from `IDEAS.md`. Offer another if they want one.

If fewer than 5 ideas are left, add some that aren't covered yet.
