#!/bin/bash
set -e
cd "$(dirname "$0")/.."

[ -f .env ] || { cp .env.example .env; echo ".env created from example"; }

echo "==> Building and starting containers"
docker compose up -d --build

echo "==> Waiting for /health"
for i in $(seq 1 30); do
  if curl -fs http://localhost:8000/health > /dev/null; then
    echo "Service is healthy"
    docker compose ps
    exit 0
  fi
  sleep 2
done

echo "Service did not become healthy"
docker compose logs --tail=50 app
exit 1