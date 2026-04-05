FROM python:3.12-slim

LABEL maintainer="docker-toolkit"
LABEL description="WatchTower - Zero-config Docker container monitoring with built-in dashboards"
LABEL version="1.0.0"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    procps \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    prometheus-client \
    docker \
    psutil \
    flask \
    requests

COPY entrypoint.sh /entrypoint.sh
COPY app/ /app/
COPY config/ /etc/watchtower/

RUN chmod +x /entrypoint.sh

EXPOSE 9090 3000

ENTRYPOINT ["/entrypoint.sh"]
