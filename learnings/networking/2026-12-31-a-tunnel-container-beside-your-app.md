# Put a home app online without opening a port

> Let people visit an app running on your home computer, without opening your network to the internet.

## The problem

Say you've built an app and it's running on a computer at home. On your own Wi-Fi it works fine. But try it from your phone at a coffee shop, and it won't load. Your router is blocking it.

Routers do this on purpose. When you open a website, your router knows you asked for it, so it lets the reply through. When someone on the internet tries to connect to your home out of the blue, it turns them away. That keeps strangers off your network, but it also blocks you when you're out.

## The usual fix, and why to skip it

You can tell your router to let people in, which is called opening a port, or port forwarding. It works, but:

- Your home's internet address becomes public, because your web address has to point at it.
- Bots scan the whole internet for open ports, so they'll find yours and start poking at your app.
- Many home addresses change now and then, which breaks your link.

## What a tunnel does instead

Your router blocks connections coming in, but it's fine with ones going out. So a tunnel starts from inside your home. Here's what happens when someone visits:

<p align="center"><img src="../../diagrams/2026-12-31-a-tunnel-container-beside-your-app.svg" width="420" alt="A visitor's request goes to the tunnel provider, then down a line that the tunnel program in your home opened, then to your app. The reply goes back the same way."></p>

1. **Visitor.** Someone opens your web address in their browser, like any other site.
2. **Tunnel provider.** This is a company such as Cloudflare. Your web address points to them, so visitors never see your home's address.
3. **Tunnel program.** This is a small program you run next to your app. When it starts, it calls the provider and keeps that line open. The visitor's request comes down that line, so you don't change anything on your router.
4. **Your app.** It gets the request from the tunnel program and answers it like normal. The visitor sees your page.

## Setting it up with Docker

You run 3 and 4 as two containers, side by side:

```yaml
services:
  web:                        # 4: your app
    image: example/app        # listens on port 8080

  tunnel:                     # 3: the tunnel program
    image: example/connector
    env_file: tunnel.env      # the secret that says which tunnel this is
```

Compose puts both on one private network, where they can find each other by service name. So you point the tunnel at `web:8080`. Don't use `localhost`, because inside the tunnel container that means the tunnel container itself.

## A real example: my Halo stats

[Halo](https://en.wikipedia.org/wiki/Halo_%28franchise%29) is a series of sci-fi shooter games. I play the competitive multiplayer, where you fight other players online, and I built a page that shows my stats from those matches. It runs on a computer at home.

The tunnel is how I get to the page. A separate program, the collector, gets my matches from Halo and saves them. Here's how it all fits together:

<p align="center"><img src="../../diagrams/2026-12-31-a-tunnel-container-beside-your-app-example.svg" width="420" alt="Two paths that meet at a database. Collecting: a collector signs in to Xbox, asks the Halo APIs for matches, and saves them. Viewing: my phone goes through Cloudflare and the tunnel to a web server, which reads the database and builds the stats page."></p>

**Collecting my matches, every two hours**

1. The collector gets my matches from Halo's APIs, but it has to sign in as me first. I signed in to my Microsoft account once, when I set it up, and Microsoft gave the collector a refresh token. That lets it sign in again later without my password. Every time it runs, it trades that token for one Halo's APIs accept, in four steps:
   - **Microsoft's login service** takes the refresh token and gives back an access token.
   - **Xbox Live's user authentication service** takes the access token and gives back a user token, which says which Xbox player I am.
   - **[Xbox Secure Token Service (XSTS)](https://learn.microsoft.com/en-us/gaming/gdk/docs/services/fundamentals/s2s-auth-calls/service-authentication/security-tokens/live-security-tokens)** takes the user token and gives back one made for Halo.
   - **Halo's token service** takes that one and gives back a "Spartan token", which works with the APIs.
2. It asks for my latest matches, sending the Spartan token with each request. I track two games, Halo: The Master Chief Collection (MCC) and Halo Infinite, and each has its own API. For every match I get things like the map, my kills and deaths, and whether I won.
3. It saves any new matches in a SQLite database.

**Looking at them from my phone**

4. I open the page's address. Cloudflare Access, Cloudflare's login service, checks that it's me.
5. Cloudflare Tunnel sends the request to cloudflared, the tunnel program on my computer.
6. cloudflared passes it over plain HTTP to my web server, which runs in its own Docker container.
7. The web server reads my matches from the database, builds the stats page, and sends it back the same way. It never contacts Halo, so it still works when Halo's APIs are down.

## What to know before you use one

- A tunnel isn't a login. Once it's running, everyone can reach your app. If the app is private, put a login in front of it, and [check the login pass in the app too](../security/2026-12-31-check-the-login-pass-yourself.md).
- You're trusting the provider, because it can read what passes through.
- If the provider or your computer goes down, so does your app.

## Read more

- [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/)
- [Networking in Docker Compose](https://docs.docker.com/compose/how-tos/networking/)
