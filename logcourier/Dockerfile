FROM python:3.12-slim

LABEL maintainer="docker-toolkit"
LABEL description="LogCourier - Universal log forwarder with auto-discovery and multi-destination support"
LABEL version="1.0.0"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    flask \
    requests \
    pyyaml \
    websocket-client

COPY entrypoint.sh /entrypoint.sh
COPY app/ /app/
COPY config/ /etc/logcourier/

RUN chmod +x /entrypoint.sh

EXPOSE 24224 8080

ENTRYPOINT ["/entrypoint.sh"]
