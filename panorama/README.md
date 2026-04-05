# Panorama - Observability Dashboard

> **Zero-config observability dashboards.** Drop-in replacement for `grafana/grafana`.

## Why Panorama?

Grafana requires:
- Complex provisioning (datasources, dashboards, plugins)
- Steep learning curve for query languages (PromQL, LogQL)
- Heavy resource usage (~300MB+ memory)
- Plugin management headaches
- Dashboard JSON import/export complexity

**Panorama** ships with pre-built dashboards that auto-detect your data sources.

## Quick Start

```bash
# Connect to existing Prometheus
docker run -d --name panorama \
  -e PROMETHEUS_URL=http://prometheus:9090 \
  -p 3000:3000 \
  ghcr.io/yourusername/panorama:latest
```

Open http://localhost:3000

## Features

- **Auto-Discovery** - Detects Prometheus, Loki, Tempo automatically
- **Pre-built Dashboards** - System, containers, Kubernetes, network
- **Zero Config** - Works with just a Prometheus URL
- **Lightweight** - ~100MB image vs 400MB+ for Grafana
- **No Plugin Management** - Everything included

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PROMETHEUS_URL` | `http://prometheus:9090` | Prometheus endpoint |
| `LOKI_URL` | `http://loki:3100` | Loki endpoint |
| `DASHBOARD_PORT` | `3000` | Dashboard port |
| `AUTH_ENABLED` | `false` | Enable basic auth |
| `REFRESH_INTERVAL` | `10s` | Auto-refresh interval |

## Docker Compose

```yaml
services:
  panorama:
    image: ghcr.io/yourusername/panorama:latest
    container_name: panorama
    environment:
      - PROMETHEUS_URL=http://prometheus:9090
      - LOKI_URL=http://loki:3100
    ports:
      - "3000:3000"
    restart: unless-stopped
```

## License

MIT - Free for personal and commercial use. Paid support available.
