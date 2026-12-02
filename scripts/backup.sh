#!/bin/bash
set -e
cd "$(dirname "$0")/.."

set -a
source .env
set +a

mkdir -p backups
FILE="backups/backup_$(date +%F_%H-%M-%S).sql"

docker compose exec -T db pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" > "$FILE"
echo "Backup saved: $FILE"

# удалить копии старше 7 дней
find backups -name "*.sql" -mtime +7 -delete