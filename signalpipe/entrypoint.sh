#!/bin/bash
set -e

GRPC_PORT="${GRPC_PORT:-4317}"
HTTP_PORT="${HTTP_PORT:-4318}"
UI_PORT="${UI_PORT:-9090}"

echo "=========================================="
echo "  SignalPipe v1.0 - Telemetry Router"
echo "=========================================="
echo "  gRPC Port:        ${GRPC_PORT}"
echo "  HTTP Port:        ${HTTP_PORT}"
echo "  UI Port:          ${UI_PORT}"
echo "=========================================="

exec python /app/main.py
