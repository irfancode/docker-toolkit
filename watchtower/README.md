# WatchTower - Container Monitoring

> **Zero-config container monitoring with built-in dashboards.** Drop-in replacement for `datadog/agent`.

## Why WatchTower?

The `datadog/agent` image requires:
- A Datadog API key (vendor lock-in)
- Complex environment variable configuration
- No built-in dashboard (requires separate Grafana)
- Data sent to Datadog cloud (privacy concerns)
- Expensive at scale ($15-23/host/month)

**WatchTower** is fully self-hosted, zero-config, and gives you immediate visibility.

## Quick Start

```bash
# One command to monitor all your containers
docker run -d \
  --name watchtower \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -p 3000:3000 \
  -p 9090:9090 \
  ghcr.io/yourusername/watchtower:latest
```

Open http://localhost:3000 for the dashboard. Metrics at http://localhost:9090/metrics.

## Features

- **Zero Configuration** - Works immediately with sensible defaults
- **Built-in Dashboard** - No Grafana needed for basic monitoring
- **Prometheus Compatible** - Export metrics to any Prometheus instance
- **Docker + Process Mode** - Works with or without Docker socket
- **Lightweight** - ~150MB image vs 600MB+ for Datadog agent
- **No Vendor Lock-in** - 100% self-hosted, your data stays yours

## Configuration

All settings via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `METRIC_PORT` | `9090` | Prometheus metrics port |
| `DASHBOARD_PORT` | `3000` | Web dashboard port |
| `SCRAPE_INTERVAL` | `15s` | Metrics collection interval |
| `CONTAINER_FILTER` | `all` | Filter: `all`, `running`, `label:<key>=<value>` |
| `LOG_LEVEL` | `info` | Log level: `debug`, `info`, `warn`, `error` |

## Docker Compose

```yaml
services:
  watchtower:
    image: ghcr.io/yourusername/watchtower:latest
    container_name: watchtower
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    ports:
      - "3000:3000"
      - "9090:9090"
    environment:
      - SCRAPE_INTERVAL=10s
      - LOG_LEVEL=info
    restart: unless-stopped
```

## Metrics Exported

| Metric | Type | Labels |
|--------|------|--------|
| `container_cpu_percent` | Gauge | `container_name`, `container_id` |
| `container_memory_mb` | Gauge | `container_name`, `container_id` |
| `container_network_rx_bytes` | Gauge | `container_name`, `container_id` |
| `container_network_tx_bytes` | Gauge | `container_name`, `container_id` |
| `container_status` | Gauge | `container_name`, `container_id` |
| `container_restarts_total` | Counter | `container_name`, `container_id` |
| `total_containers` | Gauge | - |
| `running_containers` | Gauge | - |

## Building

```bash
docker build -t watchtower .
```

## License

MIT - Free for personal and commercial use. Paid support available.
