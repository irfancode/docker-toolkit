# PulseCheck - Infrastructure Monitor

> **Lightweight infrastructure and service monitoring.** Drop-in replacement for `newrelic/infrastructure`.

## Why PulseCheck?

New Relic Infrastructure Agent requires:
- New Relic account and API key (vendor lock-in)
- Data sent to New Relic cloud
- Complex configuration for custom checks
- Expensive at scale ($0.40-0.60/host/hour)
- No self-hosted option

**PulseCheck** is fully self-hosted with HTTP/TCP health checks and system monitoring.

## Quick Start

```bash
# Start monitoring immediately
docker run -d --name pulsecheck \
  -p 8080:8080 \
  ghcr.io/yourusername/pulsecheck:latest
```

Open http://localhost:8080

## Features

- **System Monitoring** - CPU, memory, disk in real-time
- **HTTP Health Checks** - Monitor web services and APIs
- **TCP Port Checks** - Monitor databases, caches, etc.
- **Self-Hosted** - No cloud dependency, no API keys
- **Add Checks via UI** - No config file editing needed
- **Lightweight** - ~100MB image

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8080` | Dashboard port |
| `CHECK_INTERVAL` | `30s` | Health check interval |
| `CPU_THRESHOLD` | `90` | CPU alert threshold (%) |
| `MEMORY_THRESHOLD` | `85` | Memory alert threshold (%) |

## Docker Compose

```yaml
services:
  pulsecheck:
    image: ghcr.io/yourusername/pulsecheck:latest
    container_name: pulsecheck
    ports:
      - "8080:8080"
    environment:
      - CHECK_INTERVAL=15s
    restart: unless-stopped
```

## License

MIT - Free for personal and commercial use. Paid support available.
