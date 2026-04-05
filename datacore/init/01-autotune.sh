#!/bin/bash
# Auto-tuning based on available memory
TOTAL_MEM=$(grep MemTotal /proc/meminfo | awk '{print $2}')
MEM_MB=$((TOTAL_MEM / 1024))

SHARED_BUFFERS=$((MEM_MB / 4))
WORK_MEM=$((MEM_MB / 32))
MAINTENANCE_WORK_MEM=$((MEM_MB / 16))
EFFECTIVE_CACHE_SIZE=$((MEM_MB * 3 / 4))

cat >> /var/lib/postgresql/data/postgresql.conf <<EOF

# DataCore Auto-Tuning
shared_buffers = ${SHARED_BUFFERS}MB
work_mem = ${WORK_MEM}MB
maintenance_work_mem = ${MAINTENANCE_WORK_MEM}MB
effective_cache_size = ${EFFECTIVE_CACHE_SIZE}MB
EOF

echo "DataCore: Auto-tuned for ${MEM_MB}MB RAM"
