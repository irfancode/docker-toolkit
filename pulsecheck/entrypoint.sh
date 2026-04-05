#!/bin/bash
set -e

PORT="${PORT:-8080}"
CHECK_INTERVAL="${CHECK_INTERVAL:-30s}"

echo "=========================================="
echo "  PulseCheck v1.0 - Infrastructure Monitor"
echo "=========================================="
echo "  Port:             ${PORT}"
echo "  Check Interval:   ${CHECK_INTERVAL}"
echo "=========================================="

exec python /app/main.py
