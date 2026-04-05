# DataCore - Production Database

> **Production-ready PostgreSQL with auto-tuning, backups, and monitoring.** Drop-in replacement for VMware Tanzu Postgres.

## Why DataCore?

VMware Tanzu Postgres and managed databases require:
- External backup tooling and scheduling
- Manual performance tuning
- Separate monitoring setup
- Complex high-availability configuration
- Expensive licensing

**DataCore** auto-tunes, auto-backups, and auto-monitors out of the box.

## Quick Start

```bash
# Production-ready database in one command
docker run -d --name datacore \
  -e POSTGRES_PASSWORD=mysecretpassword \
  -v datacore-data:/var/lib/postgresql/data \
  -v datacore-backups:/data/backups \
  -p 5432:5432 \
  ghcr.io/yourusername/datacore:latest
```

Connect: `psql -h localhost -U appuser -d appdb`

## Features

- **Auto-Tuning** - Automatically configures PostgreSQL based on available RAM
- **Auto-Backup** - Scheduled backups with configurable retention
- **Built-in Monitoring** - Prometheus metrics exporter included
- **Slow Query Log** - Automatically logs queries over threshold
- **Security Defaults** - SCRAM-SHA-256, connection limits
- **One Command** - Production-ready PostgreSQL instantly

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_PASSWORD` | `changeme` | Database password |
| `POSTGRES_USER` | `appuser` | Database user |
| `POSTGRES_DB` | `appdb` | Database name |
| `AUTO_BACKUP` | `true` | Enable automatic backups |
| `BACKUP_SCHEDULE` | `0 2 * * *` | Cron schedule for backups |
| `MONITORING` | `true` | Enable Prometheus metrics |

## Docker Compose

```yaml
services:
  datacore:
    image: ghcr.io/yourusername/datacore:latest
    container_name: datacore
    environment:
      - POSTGRES_PASSWORD=mysecretpassword
      - AUTO_BACKUP=true
      - BACKUP_SCHEDULE=0 2 * * *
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

## License

MIT - Free for personal and commercial use. Paid support available.
