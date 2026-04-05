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

# Create or update redis config
CONF_FILE="/usr/local/etc/redis/redis.conf"
mkdir -p /usr/local/etc/redis
if [ -f "$CONF_FILE" ]; then
    sed -i "s/maxmemory .*/maxmemory ${MAX_MEMORY}/" "$CONF_FILE"
    sed -i "s/maxmemory-policy .*/maxmemory-policy ${EVICTION_POLICY}/" "$CONF_FILE"
else
    echo "bind 0.0.0.0" > "$CONF_FILE"
    echo "port ${REDIS_PORT}" >> "$CONF_FILE"
    echo "maxmemory ${MAX_MEMORY}" >> "$CONF_FILE"
    echo "maxmemory-policy ${EVICTION_POLICY}" >> "$CONF_FILE"
    echo "dir /data" >> "$CONF_FILE"
    echo "save 900 1" >> "$CONF_FILE"
    echo "save 300 10" >> "$CONF_FILE"
    echo "save 60 10000" >> "$CONF_FILE"
fi

# Start Redis in background
redis-server "$CONF_FILE" &
REDIS_PID=$!

# Start management UI
python3 /app/main.py &

wait $REDIS_PID
