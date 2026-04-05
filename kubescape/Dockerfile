FROM node:20-alpine

LABEL maintainer="docker-toolkit"
LABEL description="KubeScape - Simple Kubernetes cluster visualization and management"
LABEL version="1.0.0"

WORKDIR /app

COPY package*.json ./
RUN npm ci --only=production

COPY app/ ./app/
COPY config/ /etc/kubescape/

EXPOSE 8080

ENTRYPOINT ["node", "app/server.js"]
