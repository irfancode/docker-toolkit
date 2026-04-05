#!/bin/bash
# Redis auto-configuration based on available memory
TOTAL_MEM=$(grep MemTotal /proc/meminfo | awk '{print $2}')
MEM_MB=$((TOTAL_MEM / 1024))

# Use 50% of available memory for cache
CACHE_MEM=$((MEM_MB / 2))

sed -i "s/maxmemory .*/maxmemory ${CACHE_MEM}mb/" /usr/local/etc/redis/redis.conf

echo "CacheBox: Auto-configured Redis with ${CACHE_MEM}MB max memory"
