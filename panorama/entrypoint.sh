#!/bin/bash
set -e

PROMETHEUS_URL="${PROMETHEUS_URL:-http://prometheus:9090}"
DASHBOARD_PORT="${DASHBOARD_PORT:-3000}"
AUTH_ENABLED="${AUTH_ENABLED:-false}"

echo "=========================================="
echo "  Panorama v1.0 - Observability Dashboard"
echo "=========================================="
echo "  Prometheus URL:   ${PROMETHEUS_URL}"
echo "  Dashboard Port:   ${DASHBOARD_PORT}"
echo "  Auth Enabled:     ${AUTH_ENABLED}"
echo "=========================================="

exec python /app/main.py
