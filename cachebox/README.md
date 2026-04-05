# CacheBox - Redis Manager

> **Redis with built-in management UI, auto-tuning, and monitoring.** Drop-in replacement for VMware Tanzu Redis.

## Why CacheBox?

VMware Tanzu Redis and managed Redis require:
- External monitoring setup
- Manual memory management
- No built-in management UI
- Complex persistence configuration
- Expensive licensing

**CacheBox** is Redis with a built-in UI, auto-tuning, and zero-config setup.

## Quick Start

```bash
# Production-ready Redis with management UI
docker run -d --name cachebox \
  -v cachebox-data:/data \
  -p 6379:6379 \
  -p 8080:8080 \
  ghcr.io/yourusername/cachebox:latest
```

Connect: `redis-cli -h localhost -p 6379`
UI: http://localhost:8080

## Features

- **Built-in UI** - Browse keys, run CLI commands, monitor performance
- **Auto-Tuning** - Automatically configures memory based on available RAM
- **Persistence** - RDB snapshots configured out of the box
- **Slow Log** - Automatically logs slow commands
- **Full Redis CLI** - Run any Redis command from the UI
- **Drop-in Compatible** - Standard Redis protocol, works with any Redis client

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_PORT` | `6379` | Redis port |
| `UI_PORT` | `8080` | Management UI port |
| `MAX_MEMORY` | `256mb` | Max memory for cache |
| `EVICTION_POLICY` | `allkeys-lru` | Eviction policy |
| `PERSISTENCE` | `rdb` | Persistence mode: `rdb`, `aof`, `none` |

## Docker Compose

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
    restart: unless-stopped

volumes:
  cachebox-data:
```

## License

MIT - Free for personal and commercial use. Paid support available.
