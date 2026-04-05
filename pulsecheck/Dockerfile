FROM python:3.12-slim

LABEL maintainer="docker-toolkit"
LABEL description="PulseCheck - Lightweight infrastructure and application monitoring"
LABEL version="1.0.0"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl procps && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    flask \
    requests \
    psutil \
    pyyaml

COPY entrypoint.sh /entrypoint.sh
COPY app/ /app/
COPY config/ /etc/pulsecheck/

RUN chmod +x /entrypoint.sh

EXPOSE 8080

ENTRYPOINT ["/entrypoint.sh"]
