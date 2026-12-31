# Check the login pass, even behind a login proxy

> A login proxy protects an app only while every request goes through it. If the app also checks the signed pass, one wrong setting doesn't make it public.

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

A login proxy signs people in, then forwards their requests with a signed token (a JWT) in a header. It's tempting to stop there. But if someone turns off the login rule, or finds a route around the proxy, the app has no idea.

## What to check

| Check | What it stops |
| --- | --- |
| Signature, using the provider's published keys | Made-up tokens |
| Audience (`aud`) | A real token meant for a different app |
| Issuer (`iss`) | A real token from someone else's account |
| Expiry (`exp`) | An old token being used again |

Audience is the easy one to forget. Without it, a pass for any other app behind the same login would work on this one.

## Two habits

- **Fix the algorithm in your code**, such as `algorithms=["RS256"]`. Never use the one named in the token, because the sender chose it.
- **Refuse when unsure.** If the settings are missing or the keys can't be fetched, answer 403 rather than letting the request in.

## Read more

- [JSON Web Token best practices, RFC 8725](https://www.rfc-editor.org/rfc/rfc8725)
