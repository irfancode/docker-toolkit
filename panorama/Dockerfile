FROM python:3.12-slim

LABEL maintainer="docker-toolkit"
LABEL description="Panorama - Zero-config observability dashboards for metrics, logs, and traces"
LABEL version="1.0.0"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    flask \
    requests \
    prometheus-api-client \
    pyyaml

COPY entrypoint.sh /entrypoint.sh
COPY app/ /app/
COPY config/ /etc/panorama/
COPY dashboards/ /app/dashboards/

RUN chmod +x /entrypoint.sh

EXPOSE 3000

ENTRYPOINT ["/entrypoint.sh"]
