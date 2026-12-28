# Chess Trap Trainer

Тренажёр шахматных ловушек в дебютах. Показывает позицию прямо перед ходом-ловушкой,
принимает ход пользователя на доске и проверяет его через `python-chess`. Ведёт
прогресс по каждой ловушке.

Проект — учебный пет-проект: помимо предметной задачи (шахматы), здесь отработаны
типичные DevOps-паттерны — multi-service Docker Compose, healthcheck-цепочка,
автоматические миграции БД при старте, multi-stage сборка образов, nginx-прокси
между фронтендом и API.

## Стек

| Слой | Технологии |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy (async), Alembic, `python-chess` |
| База данных | PostgreSQL 16 |
| Frontend | React 18, Vite, TypeScript, `react-chessboard`, `chess.js` |
| Прокси | nginx (раздаёт статику + проксирует `/api/*` на backend) |
| Оркестрация | Docker Compose |

## Архитектура

```mermaid
flowchart TB
    Browser["Браузер"]
    Frontend["frontend (nginx)<br/>статика React<br/>/api → backend"]
    Backend["backend (FastAPI)<br/>python-chess<br/>бизнес-логика"]
    DB["db (PostgreSQL)"]

    Browser -->|"HTTP :3000"| Frontend
    Frontend -->|"HTTP :8000"| Backend
    Backend -->|"asyncpg :5432"| DB
```

- Браузер знает только о `:3000`. Все запросы к `/api/*` проксируются nginx на backend.
- Postgres не публикует порт наружу — доступен только из внутренней сети compose.
- Backend — единственный источник истины по правилам и позициям. Клиент не присылает FEN.

## Быстрый старт

```bash
git clone https://github.com/vanekmoskalkov0707-code/chessTrapTrainer.git
cd chessTrapTrainer
docker compose up --build -d
docker compose exec backend python -m app.seed
