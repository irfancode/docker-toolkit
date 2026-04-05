# Docker Toolkit

> **10 production-ready Docker images. Zero vendor lock-in. Built for humans.**

A curated collection of standalone Docker tools that replace complex, expensive, or vendor-locked infrastructure software. Each tool is designed to work out of the box with **zero or minimal Docker knowledge**.

## Why This Exists

Every day, teams struggle with:
- **Vendor lock-in** — Datadog, New Relic, AWS lock you into their ecosystems
- **Complexity** — Grafana, Loki, Rancher require deep expertise to configure
- **Cost** — Enterprise tools cost $50-500+/month per team
- **Over-engineering** — Simple problems solved with distributed architectures

This toolkit replaces all of that with **single-container, self-hosted alternatives** that just work.

## The Toolkit

| # | Tool | Replaces | Category | One-Liner |
|---|------|----------|----------|-----------|
| 1 | [**WatchTower**](./watchtower/) | `datadog/agent` | Monitoring | Container monitoring with built-in dashboards |
| 2 | [**KubeScape**](./kubescape/) | VMware K8s tools | Kubernetes | Simple cluster visualization |
| 3 | [**Panorama**](./panorama/) | `grafana/grafana` | Observability | Zero-config observability dashboards |
| 4 | [**LogFlow**](./logflow/) | `grafana/loki` | Log Aggregation | Log aggregation with built-in search |
| 5 | [**SignalPipe**](./signalpipe/) | `grafana/alloy` | Telemetry Router | Universal OTLP telemetry router |
| 6 | [**DataCore**](./datacore/) | VMware Postgres | Database | Production PostgreSQL with auto-tuning |
| 7 | [**KubeCaptain**](./kubecaptain/) | SUSE Rancher | Kubernetes Mgmt | Lightweight K8s management with GitOps |
| 8 | [**PulseCheck**](./pulsecheck/) | `newrelic/infrastructure` | Monitoring | Infrastructure & service health checks |
| 9 | [**CacheBox**](./cachebox/) | VMware Redis | Cache/Database | Redis with built-in management UI |
| 10 | [**LogCourier**](./logcourier/) | `aws-for-fluent-bit` | Log Forwarding | Multi-destination log forwarder |

## Quick Start

### Monitoring Stack (Replace Datadog/New Relic)

```bash
# WatchTower - Container metrics
docker run -d --name watchtower \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -p 3000:3000 -p 9090:9090 \
  ghcr.io/yourusername/watchtower:latest

# PulseCheck - Infrastructure health
docker run -d --name pulsecheck -p 8080:8080 \
  ghcr.io/yourusername/pulsecheck:latest
```

### Observability Stack (Replace Grafana)

```bash
# Panorama - Dashboards
docker run -d --name panorama \
  -e PROMETHEUS_URL=http://prometheus:9090 \
  -p 3001:3000 \
  ghcr.io/yourusername/panorama:latest

# LogFlow - Log aggregation
docker run -d --name logflow \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -p 3101:3101 \
  ghcr.io/yourusername/logflow:latest
```

### Kubernetes Stack (Replace Rancher)

```bash
# KubeCaptain - Full K8s management
docker run -d --name kubecaptain \
  -v ~/.kube/config:/root/.kube/config:ro \
  -p 8080:8080 \
  ghcr.io/yourusername/kubecaptain:latest

# KubeScape - Quick cluster view
docker run -d --name kubescape \
  -v ~/.kube/config:/root/.kube/config:ro \
  -p 8081:8080 \
  ghcr.io/yourusername/kubescape:latest
```

### Full Docker Compose Stack

```yaml
services:
  # Monitoring
  watchtower:
    image: ghcr.io/yourusername/watchtower:latest
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    ports:
      - "3000:3000"
      - "9090:9090"

  pulsecheck:
    image: ghcr.io/yourusername/pulsecheck:latest
    ports:
      - "8080:8080"

  # Observability
  panorama:
    image: ghcr.io/yourusername/panorama:latest
    environment:
      - PROMETHEUS_URL=http://prometheus:9090
    ports:
      - "3001:3000"

  logflow:
    image: ghcr.io/yourusername/logflow:latest
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - logflow-data:/data/logs
    ports:
      - "3101:3101"

  signalpipe:
    image: ghcr.io/yourusername/signalpipe:latest
    ports:
      - "4317:4317"
      - "4318:4318"
      - "9090:9090"

  # Data
  datacore:
    image: ghcr.io/yourusername/datacore:latest
    environment:
      - POSTGRES_PASSWORD=mysecretpassword
    volumes:
      - datacore-data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  cachebox:
    image: ghcr.io/yourusername/cachebox:latest
    volumes:
      - cachebox-data:/data
    ports:
      - "6379:6379"
      - "8081:8080"

  # Kubernetes
  kubecaptain:
    image: ghcr.io/yourusername/kubecaptain:latest
    volumes:
      - ~/.kube/config:/root/.kube/config:ro
    ports:
      - "8082:8080"

  # Log forwarding
  logcourier:
    image: ghcr.io/yourusername/logcourier:latest
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    ports:
      - "24224:24224"
      - "8083:8080"

volumes:
  logflow-data:
  datacore-data:
  cachebox-data:
```

## Design Principles

### 1. Single Container
Every tool runs in a single container. No sidecars, no operators, no Helm charts.

### 2. Zero Configuration
All tools work immediately with sensible defaults. Configuration is optional.

### 3. Built-in UI
Every tool includes a web UI. No separate Grafana or Kibana needed.

### 4. No Vendor Lock-in
Your data stays yours. No API keys required. No cloud dependencies.

### 5. Lightweight
Average image size: ~120MB. Average memory usage: ~50MB.

### 6. Open Source, Paid Support
MIT licensed and free forever. Enterprise support available for teams that need SLAs.

## Comparison: Before vs After

| Metric | Before (Enterprise Tools) | After (Docker Toolkit) |
|--------|--------------------------|----------------------|
| **Containers needed** | 15-30+ | 1 per tool |
| **Setup time** | Hours to days | Minutes |
| **Monthly cost** | $500-5000+ | $0 (self-hosted) |
| **Docker knowledge** | Expert | Beginner |
| **Vendor lock-in** | High | None |
| **Data privacy** | Cloud-dependent | Fully local |
| **Image sizes** | 300MB-2GB each | ~120MB each |

## For Beginners: Getting Started with Docker

### Step 1: Install Docker

**Mac:** Download [Docker Desktop](https://www.docker.com/products/docker-desktop/)
**Windows:** Download [Docker Desktop](https://www.docker.com/products/docker-desktop/)
**Linux:** `curl -fsSL https://get.docker.com | sh`

### Step 2: Verify Installation

```bash
docker --version
docker run hello-world
```

### Step 3: Run Your First Tool

```bash
docker run -d --name pulsecheck -p 8080:8080 \
  ghcr.io/yourusername/pulsecheck:latest
```

### Step 4: Open the Dashboard

Open http://localhost:8080 in your browser. That's it!

## For Advanced Users

### Building from Source

```bash
cd watchtower
docker build -t watchtower .
```

### Custom Configuration

Each tool accepts environment variables for configuration. See individual READMEs for details.

### Prometheus Integration

WatchTower, DataCore, and PulseCheck all export Prometheus metrics. Point your Prometheus instance at their `/metrics` endpoints.

### Kubernetes Deployment

All tools can run in Kubernetes:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: watchtower
spec:
  replicas: 1
  selector:
    matchLabels:
      app: watchtower
  template:
    metadata:
      labels:
        app: watchtower
    spec:
      containers:
      - name: watchtower
        image: ghcr.io/yourusername/watchtower:latest
        ports:
        - containerPort: 3000
        - containerPort: 9090
        volumeMounts:
        - name: docker-sock
          mountPath: /var/run/docker.sock
      volumes:
      - name: docker-sock
        hostPath:
          path: /var/run/docker.sock
```

## Support

- **Community:** Free — Use GitHub Issues and Discussions
- **Enterprise:** Paid — SLAs, priority support, custom integrations
- **Contact:** support@docker-toolkit.dev

## License

All tools are licensed under the **MIT License**. Free for personal and commercial use.

Paid enterprise support is available for teams that need:
- 24/7 SLA-backed support
- Custom feature development
- On-premise deployment assistance
- Training and onboarding

## Contributing

Contributions are welcome! See each tool's README for build instructions and development setup.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

**Built with ❤️ for the open source community.**
