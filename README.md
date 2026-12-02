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