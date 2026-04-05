FROM python:3.12-slim

LABEL maintainer="docker-toolkit"
LABEL description="LogFlow - Simple log aggregation with built-in search and retention management"
LABEL version="1.0.0"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    flask \
    requests \
    pyyaml \
    watchdog

COPY entrypoint.sh /entrypoint.sh
COPY app/ /app/
COPY config/ /etc/logflow/

RUN chmod +x /entrypoint.sh && mkdir -p /data/logs

EXPOSE 3100 3101

ENTRYPOINT ["/entrypoint.sh"]
