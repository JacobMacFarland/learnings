# Put a home app online without opening a port

> A small container next to your app makes the connection, so visitors can reach it without you touching your router.

<p align="center"><img src="../../diagrams/2026-12-31-a-tunnel-container-beside-your-app.svg" width="420" alt="A visitor reaches the tunnel provider over HTTPS. The visit comes down a tunnel to the tunnel container, then over HTTP to the app container."></p>

Your router won't let strangers in, but it does let you call out. So you run a small tunnel container next to your app, and it calls out to a tunnel provider. Visitors come back through that same connection. You don't have to open a port, and your home address stays out of public DNS.

## The Docker part

```yaml
services:
  web:
    image: example/app        # listens on port 8080

  tunnel:
    image: example/connector  # dials out to the provider
    env_file: tunnel.env      # the secret that says which tunnel this is
```

Compose puts both containers on one private network, where they can find each other by service name. That's why you point the tunnel at `web:8080`.

## Three things that trip people up

- Don't point the tunnel at `localhost`. Inside the tunnel container, that means the tunnel container itself. Use the service name.
- The tunnel doesn't need `ports:`. That's for reaching a container from the host machine, and containers on the same network don't use it.
- Match HTTP or HTTPS to what your app speaks. The visitor's HTTPS ends at the provider, so if your app speaks plain HTTP, set the last hop to HTTP. Otherwise you'll see `tls: first record does not look like a TLS handshake`.

## A tunnel isn't a login

Once it's running, everyone can reach your app. If the app is private, put a login in front of it, and [check the login pass in the app too](../security/2026-12-31-check-the-login-pass-yourself.md).

## Read more

- [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/)
- [Networking in Docker Compose](https://docs.docker.com/compose/how-tos/networking/)
