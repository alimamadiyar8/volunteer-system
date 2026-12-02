#!/bin/bash
set -e
cd "$(dirname "$0")/.."

if [ -z "$1" ]; then
  echo "Usage: $0 backups/backup_file.sql"
  exit 1
fi

set -a
source .env
set +a

docker compose exec -T db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" < "$1"
echo "Restored from $1"