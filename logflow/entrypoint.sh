#!/bin/bash
set -e

API_PORT="${API_PORT:-3100}"
UI_PORT="${UI_PORT:-3101}"
RETENTION_DAYS="${RETENTION_DAYS:-7}"
MAX_STORAGE_GB="${MAX_STORAGE_GB:-10}"

echo "=========================================="
echo "  LogFlow v1.0 - Log Aggregation"
echo "=========================================="
echo "  API Port:         ${API_PORT}"
echo "  UI Port:          ${UI_PORT}"
echo "  Retention:        ${RETENTION_DAYS} days"
echo "  Max Storage:      ${MAX_STORAGE_GB} GB"
echo "=========================================="

exec python /app/main.py
