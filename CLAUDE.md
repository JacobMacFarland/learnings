# Notes for Claude

This repository is public, and that includes its branches and pull requests.

## Making changes

- Never push to `main`. Try things locally first and show the owner pictures in chat, so rough versions never reach the repository.
- When it looks right, push a branch and open a pull request.
- Leave the pull request for the owner to approve. The exception is a learning they already said yes to: merge that one once its checks pass, if nothing else is in it.

## Never publish private details

- Use made-up values in code and setup. No real web addresses, names, gamertags, emails, file paths, ports, account or app IDs, tokens, or details of the owner's machines or projects. The only exception is the Halo example below.
- Don't read the owner's other repositories or conversations for material.
- Never write a real private value into a file here, even in a check or an ignore list.
- `scripts/check_private.py` must pass before every push, but it only catches common shapes. Read the page as well.

## Daily page

**Never commit or push a learning, even to a branch, until the owner says yes to that one.** Silence isn't a yes, and a yes covers only the page they were shown.

### Draft it

1. Pull `main` and start a branch. Take the top idea in `IDEAS.md` that hasn't been offered yet. Prefer ideas like the ones the owner has kept, and avoid ones like those they turned down.
2. Write `learnings/<topic>/YYYY-MM-DD-short-name.md` without committing it. Reuse a topic folder when one fits. Copy the shape of an existing page: `# title`, a one-line `> summary`, one diagram, a short explanation, and a link to official documentation. Start with the problem and why it matters, then the usual fix and its downsides if there is one, then how the idea works step by step. Only then get to setup and code. End with what to know before using it. Keep it under about 600 words, plus the real example, in plain words. Never invent personal stories.
3. Check the facts and confirm that the link exists with a web search, because documentation sites may be blocked. A new official site has to be added to `PUBLIC_DOCS` in `scripts/check_private.py`.
4. Write `diagrams/<same name as the page>.json` and run `scripts/draw.py`. Then run `node scripts/preview.js <temporary folder> <new diagram.svg>`, look at the picture, and run `scripts/check_private.py`.
5. Show the owner the whole page and the diagram as a picture, and ask whether to save it.

### Wording

Write the way you'd explain it to a friend who's learning this.

- Say "you" and "your app", use contractions, and explain any jargon in a few words.
- The title and summary have to make sense to someone who's never heard the terms. The summary is one sentence of at most 120 characters, saying what the reader gets out of it.
- The README only lists links, newest first, with the date added and that summary. Diagrams stay on the pages.
- Say who does what: "the tunnel makes the call", not "the connection is initiated".
- Name the actual service, program or API that does something, and say what it takes in and gives back. "Through Xbox" is too vague; "Xbox Secure Token Service (XSTS) takes the user token" isn't.
- Read every new or changed sentence aloud, small edits included. If you wouldn't say it that way to a friend, rewrite it.
- Make each point once. Leave out slogans, summaries, and bold labels on every bullet (the list under a diagram is the exception).
- Leave out sections of troubleshooting tips. Keep to the idea and how it works.
- Keep facts, code and warnings exact. Simpler never means less correct.
- If the `humanize-writing` skill is available, run the draft through it before showing it.

### The real example

Where it fits, end with a section called "A real example: my Halo stats" that shows the idea working in the owner's project, near the end of the page. Skip it when the idea isn't used there. Write it as the owner ("I"), and never reword the main diagram's steps: show the real parts and how they work together. When that's easier to see, add a separate `<page name>-example.json` diagram in the "system" form that `scripts/draw.py` supports, with numbered arrows and a matching list. Keep the main diagram too.

The first time Halo comes up on a page, link it and say what it is in a few words: `[Halo](https://en.wikipedia.org/wiki/Halo_%28franchise%29)`, a series of sci-fi shooter games.

Use only these facts, and ask the owner before using any other:

- It's a private web page that shows their stats from Halo's competitive multiplayer (say so, and that it means fighting other players online). It runs in Docker on a computer at home.
- Separate containers serve the page, collect matches from Halo, back up the database (SQLite), and run the tunnel. The page never contacts Halo.
- The collector runs every two hours. It swaps a saved refresh token for a Halo "Spartan token" (Microsoft's login service, Xbox Live's user authentication service, XSTS, then Halo's token service), then asks Halo's APIs (one for the Master Chief Collection, one for Infinite) for the owner's own matches, and saves new ones.
- Only the collector can read the game account's sign-in. The page can't.
- Cloudflare Tunnel (with cloudflared) provides the tunnel, and Cloudflare Access the login. The page checks the login pass itself and answers 403 without a good one.
- Backups are made every day, and before an update that changes the database.
- Every update is tested automatically, including that a visit with no pass is refused.

### Diagrams

The owner wants diagrams that look polished and are easy to read at a glance, including on a phone.

- Someone who hasn't read the page should get the idea from the diagram alone.
- One idea in 3 to 5 boxes, top to bottom. Each box says what it does here, and each arrow says what's moving.
- The boxes are numbered. Put a numbered list right under the diagram that explains each one in more detail, with the same numbers and names. Don't repeat those explanations elsewhere on the page: refer to the number instead.
- Always end with a `caption` that says the point in plain words. Use `zone` to show what's inside a boundary, such as a home network.
- Short, plain labels. `scripts/draw.py` refuses text that's too long: shorten it rather than raising a limit.
- Use `highlight` for the one link the page is about.
- Keep the light, colorful style that `scripts/draw.py` draws. Color has a meaning there (people blue, internet purple, connections orange, apps green, data teal, security gold, stop red), so pick the icon that says what the box is. If an idea needs another shape, add it there in the same style and size.

### After they answer

- **Yes:** remove the idea from `IDEAS.md`, run `scripts/update.py` to rebuild the README (don't edit between its markers by hand), run `scripts/check_private.py`, then commit, push the branch, open a pull request and merge it.
- **Changes:** make them and show it again.
- **No:** delete the draft and its diagram, and remove the idea from `IDEAS.md`. Offer another if they want one.

If fewer than 5 ideas are left, add some that aren't covered yet.
