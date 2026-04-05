FROM postgres:16-alpine

LABEL maintainer="docker-toolkit"
LABEL description="DataCore - Production-ready database with auto-backup, monitoring, and tuning"
LABEL version="1.0.0"

RUN apk add --no-cache \
    bash \
    curl \
    pgbackrest \
    cronie

COPY entrypoint.sh /entrypoint.sh
COPY app/ /app/
COPY config/ /etc/datacore/
COPY init/ /docker-entrypoint-initdb.d/

RUN chmod +x /entrypoint.sh

EXPOSE 5432 9187

ENTRYPOINT ["/entrypoint.sh"]
