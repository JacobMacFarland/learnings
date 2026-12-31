<p align="center"><img src="assets/header.svg" width="900" alt="Learnings: one idea, one diagram"></p>

<p align="center">Short notes on things I'm learning about building software.</p>

## Newest

<!-- newest:start -->
<h3 align="center"><a href="learnings/security/2026-12-31-check-the-login-pass-yourself.md">Check the login pass, even behind a login proxy</a></h3>
<p align="center"><a href="learnings/security/2026-12-31-check-the-login-pass-yourself.md"><img src="diagrams/2026-12-31-check-the-login-pass-yourself.svg" width="420" alt="A login proxy adds a signed pass. The app checks it, then shows the page or refuses."></a></p>
<p align="center">A login proxy only protects your app if every request goes through it. Have the app check the pass too, and one wrong setting won't make it public.</p>
<!-- newest:end -->

## All learnings

<!-- index:start -->
### Networking

- **[Put a home app online without opening a port](learnings/networking/2026-12-31-a-tunnel-container-beside-your-app.md)**<br>Run a small tunnel container next to your app. It calls out to the tunnel provider, and visitors come back through that same connection.

### Security

- **[Check the login pass, even behind a login proxy](learnings/security/2026-12-31-check-the-login-pass-yourself.md)**<br>A login proxy only protects your app if every request goes through it. Have the app check the pass too, and one wrong setting won't make it public.
<!-- index:end -->

## How this works

[Claude](https://github.com/anthropics/claude-code) drafts a page and its diagram each day, and I choose which ones to keep. The pages are AI-written, so check anything important against the links on each page. Every example is made up.

Ideas for future pages are in [IDEAS.md](IDEAS.md).
