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
┌─────────────┐ HTTP :3000 ┌──────────────────┐
│ Браузер │ ─────────────────► │ frontend (nginx) │
└─────────────┘ │ - статика React │
│ - /api → backend│
└────────┬─────────┘
│ HTTP :8000
▼
┌──────────────────┐
│ backend (FastAPI)│
│ - python-chess │
│ - бизнес-логика │
└────────┬─────────┘
│ asyncpg :5432
▼
┌──────────────────┐
│ db (PostgreSQL) │
└──────────────────┘


- Браузер знает только о `:3000`. Все запросы к `/api/*` проксируются nginx на backend.
- Postgres не публикует порт наружу — доступен только из внутренней сети compose.
- Backend — единственный источник истины по правилам и позициям. Клиент не присылает FEN.

## Быстрый старт

```bash
git clone https://github.com/vanekmoskalkov0707-code/chessTrapTrainer.git
cd chessTrapTrainer
docker compose up --build -d
docker compose exec backend python -m app.seed

chessTrapTrainer/
├── docker-compose.yml          # сервисы db + backend + frontend
├── backend/
│   ├── Dockerfile              # multi-stage сборка + healthcheck на python
│   ├── entrypoint.sh           # alembic upgrade head → uvicorn
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/versions/       # миграции: 0001_traps, 0002_user_progress
│   └── app/
│       ├── main.py             # FastAPI + маршруты
│       ├── db.py               # engine, AsyncSessionLocal, check_db_connection
│       ├── models.py           # SQLAlchemy: Trap, UserProgress
│       ├── schemas.py          # Pydantic-схемы запросов/ответов
│       ├── seed.py             # 26 классических ловушек
│       └── services/
│           └── trap_service.py # логика проверки хода через python-chess
└── frontend/
    ├── Dockerfile              # multi-stage: node → nginx
    ├── nginx.conf              # SPA-роутинг + /api → backend
    ├── package.json
    └── src/
        ├── api.ts              # типизированный клиент к backend
        ├── App.tsx             # список ловушек
        └── components/
            └── TrapTrainer.tsx # доска + обработка попыток
