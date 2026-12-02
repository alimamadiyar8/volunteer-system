# Volunteer Coordination System

Система координации волонтёрских проектов: учёт волонтёров, мероприятий и отработанных часов.

## Стек
Python 3.12, FastAPI, PostgreSQL 16, Docker, Docker Compose, GitHub Actions, Bash.

## Запуск
```bash
cp .env.example .env
docker compose up -d --build
curl http://localhost:8000/health
```
Документация API: http://localhost:8000/docs

## Тесты
```bash
pip install -r requirements-dev.txt
pytest
```

## Скрипты
- `scripts/deploy.sh`: развёртывание
- `scripts/status.sh`: статус и ресурсы
- `scripts/backup.sh`: резервная копия БД
- `scripts/restore.sh <файл>`: восстановление

## Архитектура
Клиент → app (FastAPI, non-root `appuser`, порт 8000) → db (PostgreSQL 16, том `pgdata`).
Сервисы работают во внутренней сети `backend`, порт БД наружу не проброшен.

## CI/CD
GitHub Actions: flake8 → pytest (с PostgreSQL service) → docker build.

## Резервное копирование
```bash
./scripts/backup.sh                      # создаёт backups/backup_<дата>.sql
./scripts/restore.sh backups/<файл>.sql  # восстановление
```
Регулярность: cron `0 2 * * * /path/scripts/backup.sh` (ежедневно в 02:00).

## Мониторинг
`/health`, `docker compose logs app`, `docker stats`, `scripts/status.sh`.

## Безопасность
`.env` в `.gitignore`, контейнер под `appuser`, порт БД не опубликован.