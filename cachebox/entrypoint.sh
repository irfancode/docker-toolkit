#!/bin/bash
set -e

REDIS_PORT="${REDIS_PORT:-6379}"
UI_PORT="${UI_PORT:-8080}"
MAX_MEMORY="${MAX_MEMORY:-256mb}"
EVICTION_POLICY="${EVICTION_POLICY:-allkeys-lru}"
PERSISTENCE="${PERSISTENCE:-rdb}"

echo "=========================================="
echo "  CacheBox v1.0 - Redis + Management UI"
echo "=========================================="
echo "  Redis Port:       ${REDIS_PORT}"
echo "  UI Port:          ${UI_PORT}"
echo "  Max Memory:       ${MAX_MEMORY}"
echo "  Eviction Policy:  ${EVICTION_POLICY}"
echo "  Persistence:      ${PERSISTENCE}"
echo "=========================================="

# Apply auto-tuning
sed -i "s/maxmemory .*/maxmemory ${MAX_MEMORY}/" /usr/local/etc/redis/redis.conf
sed -i "s/maxmemory-policy .*/maxmemory-policy ${EVICTION_POLICY}/" /usr/local/etc/redis/redis.conf

# Start Redis in background
redis-server /usr/local/etc/redis/redis.conf &
REDIS_PID=$!

# Start management UI
python3 /app/main.py &

wait $REDIS_PID
