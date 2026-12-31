# Learnings

Short notes on things I'm learning about building software. There's one idea to a page, each with a diagram, and a new one every day.

## Newest

<!-- newest:start -->
### [Check the login pass, even behind a login proxy](learnings/security/2026-12-31-check-the-login-pass-yourself.md)

A login proxy protects an app only while every request goes through it. If the app also checks the signed pass, one wrong setting doesn't make it public.

```mermaid
flowchart TD
  R["Request reaches the app"] --> P{"Has a signed pass?"}
  P -->|No| X["403 Refused"]
  P -->|Yes| S{"Signature matches the<br/>provider's public key?"}
  S -->|No| X
  S -->|Yes| A{"Made for this app,<br/>by this provider?"}
  A -->|No| X
  A -->|Yes| T{"Still in date?"}
  T -->|No| X
  T -->|Yes| O["Show the page"]
```
<!-- newest:end -->

## All learnings

<!-- index:start -->
### Data

- [Saving data from an API that forgets](learnings/data/2026-12-31-save-from-a-rolling-window.md) · 2026-12-31

### Docker

- [Give a secret to one container, not the whole stack](learnings/docker/2026-12-31-give-a-secret-to-one-container.md) · 2026-12-31

### Networking

- [With a tunnel, HTTPS can end before your app](learnings/networking/2026-12-31-tunnel-tls-ends-at-the-edge.md) · 2026-12-31

### Security

- [Check the login pass, even behind a login proxy](learnings/security/2026-12-31-check-the-login-pass-yourself.md) · 2026-12-31
<!-- index:end -->

## How this works

Once a day, a scheduled [Claude](https://github.com/anthropics/claude-code) session writes the new page and its diagram. The pages are AI-written, so check anything important against the links on each page. Every example is made up.

Ideas for future pages are in [IDEAS.md](IDEAS.md).
