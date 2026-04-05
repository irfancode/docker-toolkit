FROM python:3.12-slim

LABEL maintainer="docker-toolkit"
LABEL description="SignalPipe - Universal telemetry router for metrics, logs, and traces"
LABEL version="1.0.0"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    flask \
    requests \
    pyyaml

COPY entrypoint.sh /entrypoint.sh
COPY app/ /app/
COPY config/ /etc/signalpipe/

RUN chmod +x /entrypoint.sh

EXPOSE 4317 4318 9090

ENTRYPOINT ["/entrypoint.sh"]
