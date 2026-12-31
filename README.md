<p align="center"><img src="assets/header.svg" width="900" alt="Learnings: one idea, one diagram"></p>

<p align="center">Short notes on things I'm learning about building software.</p>

## Newest

<!-- newest:start -->
<h3 align="center"><a href="learnings/security/2026-12-31-check-the-login-pass-yourself.md">Check the login pass, even behind a login proxy</a></h3>
<p align="center"><a href="learnings/security/2026-12-31-check-the-login-pass-yourself.md"><img src="diagrams/2026-12-31-check-the-login-pass-yourself.svg" width="420" alt="A login proxy adds a signed pass. The app checks it, then shows the page or refuses."></a></p>
<p align="center">A login proxy protects an app only while every request goes through it. If the app also checks the signed pass, one wrong setting doesn't make it public.</p>
<!-- newest:end -->

## All learnings

<!-- index:start -->
### Networking

- **[With a tunnel, HTTPS can end before your app](learnings/networking/2026-12-31-tunnel-tls-ends-at-the-edge.md)**<br>The visitor's connection is HTTPS, but the last hop to your app is a separate connection with its own protocol. Set it to match what the app speaks.

### Security

- **[Check the login pass, even behind a login proxy](learnings/security/2026-12-31-check-the-login-pass-yourself.md)**<br>A login proxy protects an app only while every request goes through it. If the app also checks the signed pass, one wrong setting doesn't make it public.
<!-- index:end -->

## How this works

[Claude](https://github.com/anthropics/claude-code) drafts a page and its diagram each day, and I choose which ones to keep. The pages are AI-written, so check anything important against the links on each page. Every example is made up.

Ideas for future pages are in [IDEAS.md](IDEAS.md).
