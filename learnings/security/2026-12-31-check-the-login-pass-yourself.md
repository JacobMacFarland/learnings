# Check the login pass, even behind a login proxy

> A login proxy only protects your app if every request goes through it. Have the app check the pass too, and one wrong setting won't make it public.

<p align="center"><img src="../../diagrams/2026-12-31-check-the-login-pass-yourself.svg" width="420" alt="A login proxy adds a signed pass. The app checks it, then shows the page or refuses."></p>

A login proxy signs people in, then passes their requests to your app with a signed token (a JWT) in a header. It's tempting to stop there. But if someone turns off the login rule, or finds a way around the proxy, your app has no idea.

## What to check

| Check | What it stops |
| --- | --- |
| Signature, using the provider's published keys | Made-up tokens |
| Audience (`aud`) | A real token meant for a different app |
| Issuer (`iss`) | A real token from someone else's account |
| Expiry (`exp`) | An old token being used again |

Audience is the easy one to forget. If you skip it, a pass for any other app behind the same login works on yours too.

## Two habits

- Choose the algorithm in your code, such as `algorithms=["RS256"]`. The token names one too, but never use that, because whoever sent the token picked it.
- If you're not sure, say no. When the settings are missing or you can't fetch the keys, answer 403 instead of letting the request in.

## Read more

- [JSON Web Token best practices, RFC 8725](https://www.rfc-editor.org/rfc/rfc8725)
