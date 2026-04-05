#!/bin/bash
set -e

DB_NAME="${POSTGRES_DB:-appdb}"
DB_USER="${POSTGRES_USER:-appuser}"
DB_PASSWORD="${POSTGRES_PASSWORD:-changeme}"
AUTO_BACKUP="${AUTO_BACKUP:-true}"
BACKUP_SCHEDULE="${BACKUP_SCHEDULE:-0 2 * * *}"
MONITORING="${MONITORING:-true}"

echo "=========================================="
echo "  DataCore v1.0 - Production Database"
echo "=========================================="
echo "  Database:         ${DB_NAME}"
echo "  User:             ${DB_USER}"
echo "  Auto Backup:      ${AUTO_BACKUP}"
echo "  Monitoring:       ${MONITORING}"
echo "=========================================="

# Start cron for backups
if [ "$AUTO_BACKUP" = "true" ]; then
    echo "${BACKUP_SCHEDULE} /app/backup.sh >> /var/log/backup.log 2>&1" | crontab -
    crond
    echo "Backup scheduler started"
fi

exec docker-entrypoint.sh postgres
