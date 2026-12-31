# Have your app check who's logged in, too

> If the login in front of your app ever gets turned off by mistake, this keeps strangers out.

## The problem

Say you've put a login in front of your app. It's tempting to stop there. But if someone turns that login off, or finds a way around it, your app can't tell. It'll let anyone in.

## The fix

Have your app check for itself that each visitor logged in:

<p align="center"><img src="../../diagrams/2026-12-31-check-the-login-pass-yourself.svg" width="420" alt="You log in and get a signed pass. Your app checks the pass, then shows the page or turns you away."></p>

1. **Login proxy.** This is a service that sits in front of your app and makes people sign in. Once they have, it adds a signed pass (a token called a JWT) to their request and sends it on.
2. **Your app.** Before it shows anything, it looks for the pass and checks it.
3. **Show page.** The pass is good, so your app answers like normal.
4. **Refuse.** The pass is missing or fails a check, so your app answers with a 403 error, which means "not allowed".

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
- If you're not sure, refuse. That includes when the settings are missing or you can't fetch the keys.

## A real example: my Halo stats

[Halo](https://en.wikipedia.org/wiki/Halo_%28franchise%29) is a series of sci-fi shooter games. I have a private page that shows my stats from its competitive multiplayer, where you fight other players online, and Cloudflare Access, Cloudflare's login service, sits in front of it. The page also checks the pass itself. In Python, that's mostly one call:

```python
jwt.decode(
    token,
    key,                      # one of the login provider's published keys
    algorithms=["RS256"],
    audience=MY_APP_ID,       # made for this app
    issuer=MY_LOGIN_PROVIDER, # by my login provider
    options={"require": ["exp", "iat", "aud", "iss"]},
)
```

If anything doesn't match, that call raises an error and the page refuses. Here's how that plays out:

| Who's visiting | What the page finds | What they get |
| --- | --- | --- |
| Me, logged in | A good pass | My stats |
| A stranger, if I turn the login off by mistake | No pass | 403 |
| Someone who writes their own pass | The signature doesn't match | 403 |
| Someone with a pass for a different app | The wrong audience | 403 |

Every time I update the page, an automatic test visits it without a pass and checks that it's refused.

## Read more

- [JSON Web Token best practices, RFC 8725](https://www.rfc-editor.org/rfc/rfc8725)
