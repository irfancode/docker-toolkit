# LogFlow - Log Aggregation

> **Simple log aggregation with built-in search.** Drop-in replacement for `grafana/loki`.

## Why LogFlow?

Grafana Loki requires:
- Complex distributed architecture (ingester, querier, gateway)
- External object storage (S3, GCS) for production
- LogQL learning curve
- No built-in UI (requires Grafana)
- Storage can grow without bound (known issue)

**LogFlow** is a single container with built-in UI, automatic retention, and full-text search.

## Quick Start

```bash
# Collect Docker logs automatically
docker run -d --name logflow \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v logflow-data:/data/logs \
  -p 3101:3101 \
  ghcr.io/yourusername/logflow:latest
```

Open http://localhost:3101

## Features

- **Single Container** - No distributed architecture needed
- **Built-in UI** - Search, filter, and browse logs immediately
- **Auto Retention** - Configurable retention with automatic cleanup
- **Full-Text Search** - No query language to learn
- **Docker Log Driver** - Collects logs from all containers automatically
- **Storage Limits** - Never runs out of disk space

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `API_PORT` | `3100` | API port (Loki-compatible) |
| `UI_PORT` | `3101` | Web UI port |
| `RETENTION_DAYS` | `7` | Log retention period |
| `MAX_STORAGE_GB` | `10` | Maximum storage size |
| `DOCKER_SOCKET` | `/var/run/docker.sock` | Docker socket path |

## Docker Compose

```yaml
services:
  logflow:
    image: ghcr.io/yourusername/logflow:latest
    container_name: logflow
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - logflow-data:/data/logs
    ports:
      - "3101:3101"
    environment:
      - RETENTION_DAYS=14
      - MAX_STORAGE_GB=20
    restart: unless-stopped

volumes:
  logflow-data:
```

## Loki-Compatible API

LogFlow exposes a Loki-compatible API on port 3100, so existing Grafana dashboards and Promtail agents can connect without changes.

## License

MIT - Free for personal and commercial use. Paid support available.
