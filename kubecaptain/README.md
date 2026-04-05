# KubeCaptain - Kubernetes Management

> **Lightweight Kubernetes management with GitOps.** Drop-in replacement for SUSE Rancher.

## Why KubeCaptain?

SUSE Rancher requires:
- Heavy resource footprint (2GB+ RAM minimum)
- Complex installation (Helm, operators)
- Steep learning curve
- Enterprise licensing for advanced features
- Overkill for small/medium clusters

**KubeCaptain** runs in a single container with GitOps built in.

## Quick Start

```bash
# Connect to your cluster
docker run -d --name kubecaptain \
  -v ~/.kube/config:/root/.kube/config:ro \
  -p 8080:8080 \
  ghcr.io/yourusername/kubecaptain:latest
```

Open http://localhost:8080

## Features

- **Single Container** - No Helm, no operators
- **GitOps Built-in** - Sync manifests from Git repositories
- **Helm Charts** - Install and manage Helm releases
- **Multi-Cluster** - Manage multiple clusters from one UI
- **Terminal Access** - Exec into pods directly
- **Port Forward** - Access services locally
- **Lightweight** - ~100MB image vs 2GB+ for Rancher

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8080` | Dashboard port |
| `KUBECONFIG` | `/root/.kube/config` | Path to kubeconfig |
| `GITOPS_ENABLED` | `false` | Enable GitOps sync |
| `GITOPS_REPO` | `` | Git repository URL |
| `AUTH_ENABLED` | `false` | Enable authentication |

## Docker Compose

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

## License

MIT - Free for personal and commercial use. Paid support available.
