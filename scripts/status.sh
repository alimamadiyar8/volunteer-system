#!/bin/bash
cd "$(dirname "$0")/.."

echo "==> Containers"
docker compose ps

echo "==> Health"
curl -s -m 5 http://localhost:8000/health || echo "UNAVAILABLE"
echo

echo "==> Resources"
docker stats --no-stream