# Have your app check who's logged in, too

> If the login in front of your app ever gets turned off by mistake, this keeps strangers out.

<p align="center"><img src="../../diagrams/2026-12-31-check-the-login-pass-yourself.svg" width="420" alt="You log in and get a signed pass. Your app checks the pass, then shows the page or turns you away."></p>

A login proxy is a service that sits in front of your app and makes people sign in. Once they have, it sends their requests on to your app with a signed pass (a token called a JWT) that shows they logged in.

It's tempting to stop there. But if someone turns the login off, or finds a way around it, your app can't tell. It'll let anyone in unless it checks the pass itself.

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
