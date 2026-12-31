# Put a home app online without opening a port

> Run a small tunnel container beside your app. It dials out to the tunnel provider, and visits come back down that connection.

<p align="center"><img src="../../diagrams/2026-12-31-a-tunnel-container-beside-your-app.svg" width="420" alt="A visitor reaches the tunnel provider over HTTPS. The visit comes down a tunnel to the tunnel container, then over HTTP to the app container."></p>

Your router blocks connections coming *in*, but allows ones going *out*. A tunnel uses that. The connection starts inside your network, so there's no port to open and your home address stays out of public DNS.

## The Docker part

```yaml
services:
  web:
    image: example/app        # listens on port 8080

  tunnel:
    image: example/connector  # dials out to the provider
    env_file: tunnel.env      # the secret that says which tunnel this is
```

Compose puts both containers on one private network, where each can reach the other by its service name. So the tunnel's target is `web:8080`.

## Three things that trip people up

- **`localhost` is the wrong target.** Inside the tunnel container, `localhost` means the tunnel container itself. Use the service name.
- **The tunnel doesn't need `ports:`.** That setting is for reaching a container from the host machine. Containers on the same network don't use it.
- **HTTP or HTTPS has to match the app.** HTTPS for visitors ends at the provider. If the app speaks plain HTTP, set the last hop to HTTP, or you'll see `tls: first record does not look like a TLS handshake`.

## A tunnel isn't a login

It makes the app reachable, by everyone. If it's private, put a login in front, and [check the login pass in the app too](../security/2026-12-31-check-the-login-pass-yourself.md).

## Read more

- [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/)
- [Networking in Docker Compose](https://docs.docker.com/compose/how-tos/networking/)
