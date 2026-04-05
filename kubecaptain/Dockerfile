FROM node:20-alpine

LABEL maintainer="docker-toolkit"
LABEL description="KubeCaptain - Lightweight Kubernetes management with GitOps and multi-cluster support"
LABEL version="1.0.0"

WORKDIR /app

RUN apk add --no-cache curl bash

COPY package*.json ./
RUN npm ci --only=production

COPY app/ ./app/
COPY config/ /etc/kubecaptain/
COPY public/ ./public/

EXPOSE 8080

ENTRYPOINT ["node", "app/server.js"]
