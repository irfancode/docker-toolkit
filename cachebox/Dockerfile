FROM redis:7-alpine

LABEL maintainer="docker-toolkit"
LABEL description="CacheBox - Redis with built-in monitoring, persistence, and management UI"
LABEL version="1.0.0"

RUN apk add --no-cache bash curl python3 py3-pip && \
    pip3 install --no-cache-dir --break-system-packages flask requests redis

COPY entrypoint.sh /entrypoint.sh
COPY app/ /app/
COPY config/ /etc/cachebox/
COPY init/ /docker-entrypoint-initdb.d/

RUN chmod +x /entrypoint.sh

EXPOSE 6379 8080

ENTRYPOINT ["/entrypoint.sh"]
