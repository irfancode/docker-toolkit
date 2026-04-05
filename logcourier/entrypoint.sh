#!/bin/bash
set -e

FORWARD_PORT="${FORWARD_PORT:-24224}"
UI_PORT="${UI_PORT:-8080}"
BUFFER_SIZE="${BUFFER_SIZE:-10000}"
FLUSH_INTERVAL="${FLUSH_INTERVAL:-5s}"

echo "=========================================="
echo "  LogCourier v1.0 - Log Forwarder"
echo "=========================================="
echo "  Forward Port:     ${FORWARD_PORT}"
echo "  UI Port:          ${UI_PORT}"
echo "  Buffer Size:      ${BUFFER_SIZE}"
echo "  Flush Interval:   ${FLUSH_INTERVAL}"
echo "=========================================="

exec python /app/main.py
