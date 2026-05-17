# ipod-db-web

Web form for registering databases at FLIP TABLE;. Writes to the same local Postgres as the [`ipod-db`](../ipod-db) CLI (which lives on an iPod nano 6th gen connected over USB), so the server **has to run on the laptop** that the iPod is plugged into.

## Run locally

```sh
uv sync
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

Open <http://localhost:8000>.

## Expose publicly via ngrok

In a second terminal:

```sh
ngrok http 8000
```

Share the `https://*.ngrok.app` URL. While the tunnel is up, every form submission lands in the same Postgres DB on the iPod, and the listing on `/` shows entries from both the web and the CLI.

### Stable URL (optional)

Free ngrok URLs rotate each restart. For an event, either:
- pay for a reserved domain (~$8/mo) and run `ngrok http --domain=your.ngrok.app 8000`, or
- point a `fliptable.nyc` CNAME at the reserved domain.
