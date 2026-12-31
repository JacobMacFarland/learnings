# With a tunnel, HTTPS can end before your app

> The visitor's connection is HTTPS, but the last hop to your app is a separate connection with its own protocol. Set it to match what the app speaks.

```mermaid
flowchart LR
  V["Visitor's browser"] -->|"HTTPS"| E["Tunnel provider's edge<br/>holds the certificate"]
  C["Tunnel connector<br/>runs beside the app"] ==>|"Encrypted tunnel<br/>opened from inside"| E
  C -->|"Set to HTTP: works"| A["App<br/>speaks plain HTTP"]
  C -.->|"Set to HTTPS: handshake fails"| A
```

A tunnel lets you publish an app without opening a port on your router. A small connector runs beside the app and dials *out* to the provider. Visitors reach the provider, and their requests come back down that connection.

That makes three separate connections, and the padlock in the browser only describes the first one.

## The error

If the connector is told the app speaks HTTPS when it speaks plain HTTP, the logs show something like:

```
tls: first record does not look like a TLS handshake
```

The connector started a TLS handshake and got ordinary HTTP back. The certificate isn't the problem. The service type is.

## The fix

Point the tunnel at the protocol the app really uses, such as `http://app.example.com:8080` rather than `https://`.

Plain HTTP on that last hop is reasonable when both ends are on the same machine or private container network. If it crosses a network you don't control, give the app a certificate and use HTTPS there too.

## Read more

- [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/)
