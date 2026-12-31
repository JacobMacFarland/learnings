# Give a secret to one container, not the whole stack

> Containers in one Compose file share nothing until you mount it. Keep a secret in its own volume and mount it only where it's used.

```mermaid
flowchart LR
  I(("Internet"))
  subgraph stack["One Compose file"]
    W["Web page"]
    K["Background worker"]
    D[("Data volume")]
    S[("Secret volume")]
  end
  I -->|"visits"| W
  W --> D
  K --> D
  K -->|"only this one mounts it"| S
  K -->|"signed-in requests"| X["Outside service"]
```

The part of an app that faces visitors is the part most likely to be broken into. It often doesn't need the most valuable thing the app holds.

Splitting the work in two helps. A background worker holds the sign-in and fetches data. The web page only reads what the worker saved. They meet at the database, and a break-in at the web page doesn't reach the secret.

```yaml
services:
  web:
    volumes:
      - data:/data
  worker:
    volumes:
      - data:/data
      - secret:/secret   # nothing else mounts this

volumes:
  data:
  secret:
```

## Test it

A boundary like this can disappear with one careless line in a later change. Have CI start the stack and fail if the web container can see the mount:

```bash
if docker compose exec -T web grep -q " /secret " /proc/mounts; then
  echo "The web container can see the secret"; exit 1
fi
```

## The limit

The web page can still write to the shared data. If the worker trusts what it reads there, that's a way across, so treat it as untrusted input.

## Read more

- [Volumes in Docker](https://docs.docker.com/engine/storage/volumes/)
