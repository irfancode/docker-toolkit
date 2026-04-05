# LogCourier - Log Forwarder

> **Universal log forwarder with auto-discovery and multi-destination support.** Drop-in replacement for `amazon/aws-for-fluent-bit`.

## Why LogCourier?

AWS Fluent Bit requires:
- Complex configuration files
- AWS-specific plugins that don't work elsewhere
- No built-in UI for management
- Container can become idle (known bug)
- No visual destination management

**LogCourier** supports multiple destinations with a visual UI and works with any cloud provider.

## Quick Start

```bash
# Start log forwarding
docker run -d --name logcourier \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -p 24224:24224 \
  -p 8080:8080 \
  ghcr.io/yourusername/logcourier:latest
```

Open http://localhost:8080 to configure destinations.

## Features

- **Multi-Destination** - Forward to Elasticsearch, CloudWatch, Datadog, Splunk, Loki, or any HTTP endpoint
- **Fluent Forward Protocol** - Compatible with Docker fluentd logging driver
- **Visual Management** - Add/remove destinations from the UI
- **Auto-Discovery** - Automatically collects Docker container logs
- **Buffering & Retry** - Handles destination outages gracefully
- **Cloud Agnostic** - Works with any cloud provider, not just AWS

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `FORWARD_PORT` | `24224` | Fluent forward port |
| `UI_PORT` | `8080` | Management UI port |
| `BUFFER_SIZE` | `10000` | Max buffered log entries |
| `FLUSH_INTERVAL` | `5s` | Flush interval |

## Docker Compose

```yaml
services:
  logcourier:
    image: ghcr.io/yourusername/logcourier:latest
    container_name: logcourier
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    ports:
      - "24224:24224"
      - "8080:8080"
    restart: unless-stopped

  app:
    image: your-app:latest
    logging:
      driver: fluentd
      options:
        fluentd-address: logcourier:24224
        tag: "{{.Name}}"
```

## Supported Destinations

| Type | Description |
|------|-------------|
| `elasticsearch` | Elasticsearch/OpenSearch |
| `cloudwatch` | AWS CloudWatch Logs |
| `datadog` | Datadog Log Management |
| `splunk` | Splunk HEC |
| `loki` | Grafana Loki |
| `http` | Generic HTTP endpoint |

## License

MIT - Free for personal and commercial use. Paid support available.
