#!/bin/bash
set -e

# Defaults - all configurable via environment variables
METRIC_PORT="${METRIC_PORT:-9090}"
DASHBOARD_PORT="${DASHBOARD_PORT:-3000}"
SCRAPE_INTERVAL="${SCRAPE_INTERVAL:-15s}"
CONTAINER_FILTER="${CONTAINER_FILTER:-all}"
LOG_LEVEL="${LOG_LEVEL:-info}"

echo "=========================================="
echo "  WatchTower v1.0 - Container Monitor"
echo "=========================================="
echo "  Metrics Port:     ${METRIC_PORT}"
echo "  Dashboard Port:   ${DASHBOARD_PORT}"
echo "  Scrape Interval:  ${SCRAPE_INTERVAL}"
echo "  Container Filter: ${CONTAINER_FILTER}"
echo "  Log Level:        ${LOG_LEVEL}"
echo "=========================================="

# Mount Docker socket if not already mounted
if [ ! -S /var/run/docker.sock ]; then
    echo "WARNING: Docker socket not mounted. Monitoring will be limited."
fi

exec python /app/main.py
