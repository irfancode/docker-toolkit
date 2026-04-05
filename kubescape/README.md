# KubeScape - Kubernetes Dashboard

> **Simple Kubernetes cluster visualization.** Drop-in replacement for VMware/Rancher management UI.

## Why KubeScape?

VMware Rancher and similar Kubernetes management tools require:
- Complex Helm chart installations
- Dedicated cluster resources
- Steep learning curve
- Enterprise licensing costs
- Heavy resource footprint

**KubeScape** runs as a single container with zero dependencies.

## Quick Start

```bash
# Inside a cluster
docker run -d --name kubescape -p 8080:8080 ghcr.io/yourusername/kubescape:latest

# With kubeconfig mounted
docker run -d --name kubescape \
  -v ~/.kube/config:/root/.kube/config:ro \
  -p 8080:8080 \
  ghcr.io/yourusername/kubescape:latest
```

Open http://localhost:8080

## Features

- **Single Container** - No Helm, no operators, no CRDs
- **Cluster Overview** - Nodes, pods, deployments, services at a glance
- **Pod Viewer** - Status, restarts, age, namespace
- **Log Viewer** - View container logs directly
- **Service Map** - Visualize service connections
- **Event Stream** - Real-time cluster events
- **Lightweight** - ~80MB image vs 500MB+ for Rancher

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8080` | Dashboard port |
| `KUBECONFIG` | `/root/.kube/config` | Path to kubeconfig |
| `IN_CLUSTER` | `true` | Use in-cluster config |
| `NAMESPACE` | `all` | Filter by namespace |
| `AUTH_ENABLED` | `false` | Enable basic auth |
| `AUTH_USERNAME` | `` | Basic auth username |
| `AUTH_PASSWORD` | `` | Basic auth password |

## Docker Compose

```yaml
services:
  kubescape:
    image: ghcr.io/yourusername/kubescape:latest
    container_name: kubescape
    volumes:
      - ~/.kube/config:/root/.kube/config:ro
    ports:
      - "8080:8080"
    restart: unless-stopped
```

## Building

```bash
docker build -t kubescape .
```

## License

MIT - Free for personal and commercial use. Paid support available.
