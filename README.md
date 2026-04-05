# Docker Toolkit

> **10 production-ready Docker images. Zero vendor lock-in. Built for humans.**

A curated collection of standalone Docker tools that replace complex, expensive, or vendor-locked infrastructure software. Each tool is designed to work out of the box with **zero or minimal Docker knowledge**.

---

## Table of Contents

- [Why This Exists](#why-this-exists)
- [The Toolkit](#the-toolkit)
- [Prerequisites](#prerequisites)
- [Tool 1: WatchTower — Container Monitoring](#1-watchtower--container-monitoring)
- [Tool 2: PulseCheck — Infrastructure Monitor](#2-pulsecheck--infrastructure-monitor)
- [Tool 3: LogFlow — Log Aggregation](#3-logflow--log-aggregation)
- [Tool 4: Panorama — Observability Dashboard](#4-panorama--observability-dashboard)
- [Tool 5: SignalPipe — Telemetry Router](#5-signalpipe--telemetry-router)
- [Tool 6: DataCore — Production Database](#6-datacore--production-database)
- [Tool 7: CacheBox — Redis Manager](#7-cachebox--redis-manager)
- [Tool 8: KubeCaptain — Kubernetes Management](#8-kubecaptain--kubernetes-management)
- [Tool 9: KubeScape — Kubernetes Visualization](#9-kubescape--kubernetes-visualization)
- [Tool 10: LogCourier — Log Forwarder](#10-logcourier--log-forwarder)
- [Full Stack: Docker Compose](#full-stack-docker-compose)
- [Building from Source](#building-from-source)
- [Design Principles](#design-principles)
- [Comparison: Before vs After](#comparison-before-vs-after)
- [Support & License](#support--license)

---

## Why This Exists

Every day, teams struggle with:

- **Vendor lock-in** — Datadog, New Relic, AWS lock you into their ecosystems
- **Complexity** — Grafana, Loki, Rancher require deep expertise to configure
- **Cost** — Enterprise tools cost $50-500+/month per team
- **Over-engineering** — Simple problems solved with distributed architectures

This toolkit replaces all of that with **single-container, self-hosted alternatives** that just work.

---

## The Toolkit

| # | Tool | Replaces | Category | Port(s) |
|---|------|----------|----------|---------|
| 1 | [**WatchTower**](#1-watchtower--container-monitoring) | `datadog/agent` | Monitoring | 3000, 9090 |
| 2 | [**PulseCheck**](#2-pulsecheck--infrastructure-monitor) | `newrelic/infrastructure` | Monitoring | 8080 |
| 3 | [**LogFlow**](#3-logflow--log-aggregation) | `grafana/loki` | Log Aggregation | 3100, 3101 |
| 4 | [**Panorama**](#4-panorama--observability-dashboard) | `grafana/grafana` | Observability | 3000 |
| 5 | [**SignalPipe**](#5-signalpipe--telemetry-router) | `grafana/alloy` | Telemetry Router | 4317, 4318, 9090 |
| 6 | [**DataCore**](#6-datacore--production-database) | VMware Postgres | Database | 5432, 9187 |
| 7 | [**CacheBox**](#7-cachebox--redis-manager) | VMware Redis | Cache/Database | 6379, 8080 |
| 8 | [**KubeCaptain**](#8-kubecaptain--kubernetes-management) | SUSE Rancher | Kubernetes Mgmt | 8080 |
| 9 | [**KubeScape**](#9-kubescape--kubernetes-visualization) | VMware K8s tools | Kubernetes | 8080 |
| 10 | [**LogCourier**](#10-logcourier--log-forwarder) | `aws-for-fluent-bit` | Log Forwarding | 24224, 8080 |

---

## Prerequisites

- **Docker** installed and running ([Install Docker](https://docs.docker.com/get-docker/))
- **Docker Compose** (optional, for running multiple tools together)
- **~2GB free disk space** for all 10 images combined

Verify Docker is running:
```bash
docker --version
docker ps
```

---

## 1. WatchTower — Container Monitoring

**Replaces:** `datadog/agent` | **Dashboard:** http://localhost:3000 | **Metrics:** http://localhost:9090/metrics

WatchTower monitors all your Docker containers in real-time with a built-in dashboard and Prometheus-compatible metrics export.

### Step-by-Step

**Step 1: Pull or build the image**
```bash
# Option A: Use pre-built image (when published)
docker pull ghcr.io/yourusername/watchtower:latest

# Option B: Build from source
cd watchtower
docker build -t watchtower .
cd ..
```

**Step 2: Run the container**
```bash
docker run -d \
  --name watchtower \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -p 3000:3000 \
  -p 9090:9090 \
  ghcr.io/yourusername/watchtower:latest
```

> **Note:** The Docker socket mount (`-v /var/run/docker.sock:/var/run/docker.sock:ro`) is required for WatchTower to see your running containers.

**Step 3: Verify it's running**
```bash
docker ps | grep watchtower
# Should show: UP, ports 3000->3000, 9090->9090
```

**Step 4: Open the dashboard**
- Open http://localhost:3000 in your browser
- You'll see a real-time table of all containers with CPU%, memory, network I/O, and status
- The dashboard auto-refreshes every 15 seconds

**Step 5: Check Prometheus metrics**
```bash
curl http://localhost:9090/metrics
# Returns metrics like:
# container_cpu_percent{container_name="watchtower",container_id="abc123"} 2.5
# container_memory_mb{container_name="watchtower",container_id="abc123"} 85.3
# total_containers 5
# running_containers 4
```

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `METRIC_PORT` | `9090` | Prometheus metrics port |
| `DASHBOARD_PORT` | `3000` | Web dashboard port |
| `SCRAPE_INTERVAL` | `15s` | Metrics collection interval |
| `CONTAINER_FILTER` | `all` | Filter: `all`, `running`, or `label:<key>=<value>` |
| `LOG_LEVEL` | `info` | Log level: `debug`, `info`, `warn`, `error` |

### Example with custom settings
```bash
docker run -d --name watchtower \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -p 3000:3000 -p 9090:9090 \
  -e SCRAPE_INTERVAL=10s \
  -e LOG_LEVEL=debug \
  ghcr.io/yourusername/watchtower:latest
```

### What You Get
- Real-time container CPU, memory, network usage
- Container status (running/stopped) with color indicators
- Total/running/stopped container counts
- Prometheus-compatible metrics for external scraping
- Fallback to system process metrics when Docker socket is unavailable

---

## 2. PulseCheck — Infrastructure Monitor

**Replaces:** `newrelic/infrastructure` | **Dashboard:** http://localhost:8080

PulseCheck monitors your host system (CPU, memory, disk) and performs HTTP/TCP health checks against your services.

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name pulsecheck \
  -p 8080:8080 \
  ghcr.io/yourusername/pulsecheck:latest
```

**Step 2: Verify it's running**
```bash
docker ps | grep pulsecheck
# Should show: UP, port 8080->8080
```

**Step 3: Open the dashboard**
- Open http://localhost:8080
- You'll see system metrics (CPU%, Memory%, Disk%, Uptime)
- Default HTTP checks: Google DNS and Cloudflare
- Default TCP check: DNS port 53 on 8.8.8.8

**Step 4: Add your own health checks**
- Use the "Add Check" form in the UI to add HTTP endpoints
- Example: Add `https://your-api.com/health` as "My API"
- Checks run every 30 seconds and show status (UP/DOWN) with latency

**Step 5: Check the API directly**
```bash
curl http://localhost:8080/api/status
# Returns:
# {
#   "system": { "cpu": 12.5, "memory": 68, "disk": 45, "uptime": "2h 15m" },
#   "http_checks": [ { "name": "Google DNS", "status": "up", "latency": 92 } ],
#   "tcp_checks": [ { "name": "DNS (53)", "status": "up", "latency": 15 } ]
# }
```

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8080` | Dashboard port |
| `CHECK_INTERVAL` | `30s` | Health check interval |
| `CPU_THRESHOLD` | `90` | CPU alert threshold (%) |
| `MEMORY_THRESHOLD` | `85` | Memory alert threshold (%) |

### Docker Compose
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

---

## 3. LogFlow — Log Aggregation

**Replaces:** `grafana/loki` | **UI:** http://localhost:3101 | **API:** http://localhost:3100

LogFlow collects, stores, and lets you search logs from all your containers with full-text search, filtering, and live tail.

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name logflow \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -v logflow-data:/data/logs \
  -p 3101:3101 \
  ghcr.io/yourusername/logflow:latest
```

**Step 2: Verify it's running**
```bash
docker ps | grep logflow
# Should show: UP, port 3101->3101
```

**Step 3: Open the log UI**
- Open http://localhost:3101
- You'll see sample logs immediately (50 pre-generated entries)
- Use the search bar to filter logs by keyword
- Filter by level: Info, Warn, Error
- Filter by source: web-frontend, api-server, worker, etc.
- Toggle "Live: ON" for auto-refresh every 3 seconds

**Step 4: Push logs via API**
```bash
curl -X POST http://localhost:3101/api/push \
  -H "Content-Type: application/json" \
  -d '{"source": "my-app", "level": "error", "msg": "Connection timeout"}'
```

**Step 5: Search logs via API**
```bash
curl "http://localhost:3101/api/logs?search=error&level=error&limit=50"
```

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `API_PORT` | `3100` | API port (Loki-compatible) |
| `UI_PORT` | `3101` | Web UI port |
| `RETENTION_DAYS` | `7` | Log retention period |
| `MAX_STORAGE_GB` | `10` | Maximum storage size |

### Docker Compose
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

  # Your app sends logs to LogFlow via Fluentd driver
  myapp:
    image: your-app:latest
    logging:
      driver: fluentd
      options:
        fluentd-address: logflow:3100
        tag: "{{ '{{' }}.Name{{ '}}' }}"

volumes:
  logflow-data:
```

---

## 4. Panorama — Observability Dashboard

**Replaces:** `grafana/grafana` | **Dashboard:** http://localhost:3000

Panorama provides pre-built observability dashboards that auto-detect your Prometheus, Loki, and Tempo data sources.

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name panorama \
  -e PROMETHEUS_URL=http://prometheus:9090 \
  -p 3000:3000 \
  ghcr.io/yourusername/panorama:latest
```

> **Note:** Without a real Prometheus instance, Panorama still loads with demo data. Connect it to your Prometheus for live metrics.

**Step 2: Verify it's running**
```bash
docker ps | grep panorama
# Should show: UP, port 3000->3000
```

**Step 3: Open the dashboard**
- Open http://localhost:3000
- You'll see metric cards (Targets Up, CPU, Memory, Disk I/O, Network)
- Tab between: System, Containers, Network, Logs views
- Select time range: 15m, 1h, 6h, 24h

**Step 4: Connect to your Prometheus**
```bash
docker run -d --name panorama \
  -e PROMETHEUS_URL=http://your-prometheus-host:9090 \
  -p 3000:3000 \
  ghcr.io/yourusername/panorama:latest
```

**Step 5: Check the API**
```bash
curl http://localhost:3000/api/metrics?range=1h
# Returns summary metrics and chart data
```

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PROMETHEUS_URL` | `http://prometheus:9090` | Prometheus endpoint |
| `LOKI_URL` | `http://loki:3100` | Loki endpoint |
| `DASHBOARD_PORT` | `3000` | Dashboard port |
| `AUTH_ENABLED` | `false` | Enable basic auth |
| `REFRESH_INTERVAL` | `10s` | Auto-refresh interval |

### Docker Compose
```yaml
services:
  panorama:
    image: ghcr.io/yourusername/panorama:latest
    container_name: panorama
    environment:
      - PROMETHEUS_URL=http://prometheus:9090
      - LOKI_URL=http://logflow:3100
    ports:
      - "3000:3000"
    restart: unless-stopped
```

---

## 5. SignalPipe — Telemetry Router

**Replaces:** `grafana/alloy` | **UI:** http://localhost:9090 | **OTLP gRPC:** localhost:4317 | **OTLP HTTP:** localhost:4318

SignalPipe receives OpenTelemetry Protocol (OTLP) telemetry and routes it to multiple destinations with a visual pipeline manager.

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name signalpipe \
  -p 4317:4317 \
  -p 4318:4318 \
  -p 9090:9090 \
  ghcr.io/yourusername/signalpipe:latest
```

**Step 2: Verify it's running**
```bash
docker ps | grep signalpipe
# Should show: UP, ports 4317, 4318, 9090
```

**Step 3: Open the management UI**
- Open http://localhost:9090
- You'll see three pipeline cards: Metrics, Logs, Traces
- Each shows received/forwarded/dropped counts

**Step 4: Point your OTLP exporters to SignalPipe**
```bash
# For any OpenTelemetry-enabled application:
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317   # gRPC
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318   # HTTP
```

**Step 5: Configure destinations via API**
```bash
# Route metrics to Prometheus remote write
curl -X POST http://localhost:9090/api/destinations \
  -H "Content-Type: application/json" \
  -d '{"type":"metrics","url":"http://prometheus:9090/api/v1/write"}'

# Route logs to Loki
curl -X POST http://localhost:9090/api/destinations \
  -H "Content-Type: application/json" \
  -d '{"type":"logs","url":"http://logflow:3100/loki/api/v1/push"}'
```

**Step 6: Send test telemetry**
```bash
curl -X POST http://localhost:4318/v1/logs \
  -H "Content-Type: application/json" \
  -d '{"resourceLogs":[]}'
```

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `GRPC_PORT` | `4317` | OTLP gRPC port |
| `HTTP_PORT` | `4318` | OTLP HTTP port |
| `UI_PORT` | `9090` | Management UI port |

### Docker Compose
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

---

## 6. DataCore — Production Database

**Replaces:** VMware Tanzu Postgres | **Connection:** localhost:5432 | **Metrics:** localhost:9187

DataCore is production-ready PostgreSQL with auto-tuning, scheduled backups, and built-in monitoring.

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name datacore \
  -e POSTGRES_PASSWORD=mysecretpassword \
  -v datacore-data:/var/lib/postgresql/data \
  -v datacore-backups:/data/backups \
  -p 5432:5432 \
  ghcr.io/yourusername/datacore:latest
```

**Step 2: Wait for initialization (10-15 seconds)**
```bash
docker logs datacore --follow
# Wait for: "database system is ready to accept connections"
```

**Step 3: Connect to the database**
```bash
# Using psql (default user: postgres)
docker exec -it datacore psql -U postgres

# Or from your host machine
psql -h localhost -U postgres -d postgres
# Password: mysecretpassword
```

**Step 4: Create your database and user**
```sql
CREATE DATABASE appdb;
CREATE USER appuser WITH PASSWORD 'changeme';
GRANT ALL PRIVILEGES ON DATABASE appdb TO appuser;
```

**Step 5: Verify auto-tuning**
```bash
docker exec datacore cat /var/lib/postgresql/data/postgresql.conf | grep "DataCore"
# Shows auto-tuned values based on available RAM
```

**Step 6: Check backup status**
```bash
docker exec datacore ls -la /data/backups/
# Backups run on schedule (default: daily at 2 AM)
```

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_PASSWORD` | `changeme` | Database password |
| `POSTGRES_USER` | `appuser` | Database user |
| `POSTGRES_DB` | `appdb` | Database name |
| `AUTO_BACKUP` | `true` | Enable automatic backups |
| `BACKUP_SCHEDULE` | `0 2 * * *` | Cron schedule for backups |
| `MONITORING` | `true` | Enable Prometheus metrics |

### Docker Compose
```yaml
services:
  datacore:
    image: ghcr.io/yourusername/datacore:latest
    container_name: datacore
    environment:
      - POSTGRES_PASSWORD=mysecretpassword
      - POSTGRES_USER=appuser
      - POSTGRES_DB=appdb
      - AUTO_BACKUP=true
    volumes:
      - datacore-data:/var/lib/postgresql/data
      - datacore-backups:/data/backups
    ports:
      - "5432:5432"
      - "9187:9187"
    restart: unless-stopped

volumes:
  datacore-data:
  datacore-backups:
```

---

## 7. CacheBox — Redis Manager

**Replaces:** VMware Tanzu Redis | **Redis:** localhost:6379 | **UI:** http://localhost:8080

CacheBox is Redis with a built-in management UI for browsing keys, running CLI commands, and monitoring performance.

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name cachebox \
  -v cachebox-data:/data \
  -p 6379:6379 \
  -p 8080:8080 \
  ghcr.io/yourusername/cachebox:latest
```

**Step 2: Verify Redis is running**
```bash
docker exec cachebox redis-cli ping
# Should return: PONG
```

**Step 3: Open the management UI**
- Open http://localhost:8080
- You'll see: Total Keys, Memory Used, Connections, Ops/sec, Hit Rate
- Browse keys table with type, TTL, and size
- Use the built-in Redis CLI to run commands

**Step 4: Use Redis from your application**
```bash
# From command line
redis-cli -h localhost -p 6379

# From Python
import redis
r = redis.Redis(host='localhost', port=6379)
r.set('hello', 'world')
r.get('hello')  # Returns: b'world'
```

**Step 5: Run CLI commands from the UI**
- Type commands like `GET mykey`, `SET mykey value`, `KEYS *`, `INFO`
- Results appear in the CLI output panel

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_PORT` | `6379` | Redis port |
| `UI_PORT` | `8080` | Management UI port |
| `MAX_MEMORY` | `256mb` | Max memory for cache |
| `EVICTION_POLICY` | `allkeys-lru` | Eviction policy |
| `PERSISTENCE` | `rdb` | Persistence mode: `rdb`, `aof`, `none` |

### Docker Compose
```yaml
services:
  cachebox:
    image: ghcr.io/yourusername/cachebox:latest
    container_name: cachebox
    volumes:
      - cachebox-data:/data
    ports:
      - "6379:6379"
      - "8080:8080"
    environment:
      - MAX_MEMORY=512mb
      - EVICTION_POLICY=allkeys-lru
    restart: unless-stopped

volumes:
  cachebox-data:
```

---

## 8. KubeCaptain — Kubernetes Management

**Replaces:** SUSE Rancher | **Dashboard:** http://localhost:8080

KubeCaptain provides lightweight Kubernetes cluster management with GitOps, Helm charts, and multi-cluster support.

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name kubecaptain \
  -v ~/.kube/config:/root/.kube/config:ro \
  -p 8080:8080 \
  ghcr.io/yourusername/kubecaptain:latest
```

> **Note:** The kubeconfig mount gives KubeCaptain access to your Kubernetes cluster. If you don't have a cluster, it still runs with demo data.

**Step 2: Verify it's running**
```bash
docker ps | grep kubecaptain
# Should show: UP, port 8080->8080
```

**Step 3: Open the dashboard**
- Open http://localhost:8080
- You'll see the cluster dashboard with:
  - Nodes count and health status
  - Pods (running/pending/failed)
  - Deployments count
  - Services breakdown
  - Recent events table
  - GitOps status panel

**Step 4: Navigate the sidebar**
- **Dashboard** — Cluster overview
- **Workloads** — Pods, deployments, replicasets
- **Services** — ClusterIP, LoadBalancer, NodePort
- **ConfigMaps** — Configuration management
- **GitOps** — Sync from Git repositories
- **Helm Charts** — Install and manage releases
- **Terminal** — Exec into pods
- **Settings** — Cluster and auth configuration

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8080` | Dashboard port |
| `KUBECONFIG` | `/root/.kube/config` | Path to kubeconfig |
| `GITOPS_ENABLED` | `false` | Enable GitOps sync |
| `GITOPS_REPO` | `` | Git repository URL |
| `AUTH_ENABLED` | `false` | Enable authentication |

### Docker Compose
```yaml
services:
  kubecaptain:
    image: ghcr.io/yourusername/kubecaptain:latest
    container_name: kubecaptain
    volumes:
      - ~/.kube/config:/root/.kube/config:ro
    ports:
      - "8080:8080"
    restart: unless-stopped
```

---

## 9. KubeScape — Kubernetes Visualization

**Replaces:** VMware Kubernetes tools | **Dashboard:** http://localhost:8080

KubeScape provides simple Kubernetes cluster visualization with pod viewer, deployment manager, service map, and event stream.

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name kubescape \
  -v ~/.kube/config:/root/.kube/config:ro \
  -p 8080:8080 \
  ghcr.io/yourusername/kubescape:latest
```

> **Note:** Use a different host port if running alongside KubeCaptain (e.g., `-p 8081:8080`).

**Step 2: Verify it's running**
```bash
docker ps | grep kubescape
# Should show: UP, port 8080->8080
```

**Step 3: Open the dashboard**
- Open http://localhost:8080
- View cluster resources, pod details, and deployment status

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8080` | Dashboard port |
| `KUBECONFIG` | `/root/.kube/config` | Path to kubeconfig |

### Running Both Kube Tools Together
```bash
# KubeCaptain on port 8080
docker run -d --name kubecaptain \
  -v ~/.kube/config:/root/.kube/config:ro \
  -p 8080:8080 \
  ghcr.io/yourusername/kubecaptain:latest

# KubeScape on port 8081
docker run -d --name kubescape \
  -v ~/.kube/config:/root/.kube/config:ro \
  -p 8081:8080 \
  ghcr.io/yourusername/kubescape:latest
```

---

## 10. LogCourier — Log Forwarder

**Replaces:** `aws-for-fluent-bit` | **UI:** http://localhost:8080 | **Fluent Forward:** localhost:24224

LogCourier is a universal log forwarder that receives logs via Fluentd protocol and forwards them to multiple destinations (Elasticsearch, CloudWatch, Datadog, Splunk, Loki).

### Step-by-Step

**Step 1: Run the container**
```bash
docker run -d --name logcourier \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  -p 24224:24224 \
  -p 8080:8080 \
  ghcr.io/yourusername/logcourier:latest
```

**Step 2: Verify it's running**
```bash
docker ps | grep logcourier
# Should show: UP, ports 24224->24224, 8080->8080
```

**Step 3: Open the management UI**
- Open http://localhost:8080
- You'll see: Received, Forwarded, Dropped, Errors, Buffer Size stats
- Add destinations via the form (Elasticsearch, CloudWatch, Datadog, Splunk, Loki, HTTP)

**Step 4: Add a log destination**
```bash
curl -X POST http://localhost:8080/api/outputs \
  -H "Content-Type: application/json" \
  -d '{"type":"elasticsearch","url":"http://elasticsearch:9200","index":"my-logs"}'
```

**Step 5: Configure your apps to send logs**
```yaml
# Docker Compose — any container can send logs to LogCourier
services:
  myapp:
    image: your-app:latest
    logging:
      driver: fluentd
      options:
        fluentd-address: logcourier:24224
        tag: "{{ '{{' }}.Name{{ '}}' }}"
```

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `FLUENT_PORT` | `24224` | Fluentd forward protocol port |
| `UI_PORT` | `8080` | Management UI port |

### Docker Compose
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
```

---

## Full Stack: Docker Compose

Run the entire toolkit with a single command:

```yaml
# docker-compose.yml
services:
  # === MONITORING ===
  watchtower:
    image: ghcr.io/yourusername/watchtower:latest
    container_name: watchtower
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    ports:
      - "3000:3000"
      - "9090:9090"
    restart: unless-stopped

  pulsecheck:
    image: ghcr.io/yourusername/pulsecheck:latest
    container_name: pulsecheck
    ports:
      - "8080:8080"
    restart: unless-stopped

  # === OBSERVABILITY ===
  panorama:
    image: ghcr.io/yourusername/panorama:latest
    container_name: panorama
    environment:
      - PROMETHEUS_URL=http://prometheus:9090
    ports:
      - "3001:3000"
    restart: unless-stopped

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

  signalpipe:
    image: ghcr.io/yourusername/signalpipe:latest
    container_name: signalpipe
    ports:
      - "4317:4317"
      - "4318:4318"
      - "9091:9090"
    restart: unless-stopped

  # === DATA ===
  datacore:
    image: ghcr.io/yourusername/datacore:latest
    container_name: datacore
    environment:
      - POSTGRES_PASSWORD=mysecretpassword
      - POSTGRES_USER=appuser
      - POSTGRES_DB=appdb
    volumes:
      - datacore-data:/var/lib/postgresql/data
      - datacore-backups:/data/backups
    ports:
      - "5432:5432"
      - "9187:9187"
    restart: unless-stopped

  cachebox:
    image: ghcr.io/yourusername/cachebox:latest
    container_name: cachebox
    volumes:
      - cachebox-data:/data
    ports:
      - "6379:6379"
      - "8081:8080"
    environment:
      - MAX_MEMORY=512mb
    restart: unless-stopped

  # === KUBERNETES ===
  kubecaptain:
    image: ghcr.io/yourusername/kubecaptain:latest
    container_name: kubecaptain
    volumes:
      - ~/.kube/config:/root/.kube/config:ro
    ports:
      - "8082:8080"
    restart: unless-stopped

  # === LOG FORWARDING ===
  logcourier:
    image: ghcr.io/yourusername/logcourier:latest
    container_name: logcourier
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    ports:
      - "24224:24224"
      - "8083:8080"
    restart: unless-stopped

volumes:
  logflow-data:
  datacore-data:
  datacore-backups:
  cachebox-data:
```

**Start everything:**
```bash
docker compose up -d
```

**Stop everything:**
```bash
docker compose down
```

---

## Building from Source

Each tool can be built independently:

```bash
# Build a single tool
cd watchtower
docker build -t watchtower .

# Build all tools
for dir in watchtower pulsecheck logflow panorama signalpipe datacore cachebox kubecaptain kubescape logcourier; do
  echo "Building $dir..."
  docker build -t "docker-toolkit/$dir:latest" "$dir"
done
```

---

## Design Principles

1. **Single Container** — Every tool runs in one container. No sidecars, no operators, no Helm charts.
2. **Zero Configuration** — All tools work immediately with sensible defaults. Configuration is optional.
3. **Built-in UI** — Every tool includes a web UI. No separate Grafana or Kibana needed.
4. **No Vendor Lock-in** — Your data stays yours. No API keys required. No cloud dependencies.
5. **Lightweight** — Average image size: ~120MB. Average memory usage: ~50MB.
6. **Open Source, Paid Support** — MIT licensed and free forever. Enterprise support available.

---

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

---

## Support & License

- **Community:** Free — Use GitHub Issues and Discussions
- **Enterprise:** Paid — SLAs, priority support, custom integrations
- **Contact:** support@docker-toolkit.dev

All tools are licensed under the **MIT License**. Free for personal and commercial use.

### Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Submit a pull request

---

**Built for the open source community.**
