# SignalPipe - Telemetry Router

> **Universal telemetry router for metrics, logs, and traces.** Drop-in replacement for `grafana/alloy` and `datadog/agent` telemetry routing.

## Why SignalPipe?

Grafana Alloy and Datadog telemetry routing require:
- Complex pipeline configuration (YAML/HCL)
- Steep learning curve for processing languages
- No visual pipeline builder
- Difficult debugging of data flow
- Heavy resource usage

**SignalPipe** provides a simple HTTP API with visual pipeline management.

## Quick Start

```bash
# Start the telemetry router
docker run -d --name signalpipe \
  -p 4317:4317 \
  -p 4318:4318 \
  -p 9090:9090 \
  ghcr.io/yourusername/signalpipe:latest
```

Point your OTLP exporters to `http://localhost:4317` (gRPC) or `http://localhost:4318` (HTTP).

## Features

- **OTLP Native** - Full OpenTelemetry Protocol support
- **Visual Pipeline** - See data flow in real-time
- **Multi-Destination** - Route to Prometheus, Loki, Jaeger, etc.
- **Built-in Buffering** - Handles destination outages gracefully
- **Lightweight** - ~120MB image

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `GRPC_PORT` | `4317` | OTLP gRPC port |
| `HTTP_PORT` | `4318` | OTLP HTTP port |
| `UI_PORT` | `9090` | Management UI port |

## Docker Compose

```yaml
services:
  signalpipe:
    image: ghcr.io/yourusername/signalpipe:latest
    container_name: signalpipe
    ports:
      - "4317:4317"
      - "4318:4318"
      - "9090:9090"
    restart: unless-stopped
```

## License

MIT - Free for personal and commercial use. Paid support available.
