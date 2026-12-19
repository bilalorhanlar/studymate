# StudyMate

A small assignment tracker API for students, built for the ESOF401 *Software Deployment &
Maintenance* final project (İstanbul Nişantaşı University).

Team: Musa Çelik (20232022863), Bilal Orhanlar (20212022329)

> Project status and the remaining work are tracked in [docs/PHASES.md](docs/PHASES.md).
> Phase 1 (application) is done; Docker/CI (phase 2) and monitoring (phase 3) come next.

## Features

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Service health, returns `{"status":"ok"}` |
| GET | `/tasks` | List assignments, ordered by due date |
| POST | `/tasks` | Create an assignment (`title`, `due_date`) |
| PATCH | `/tasks/{id}` | Mark an assignment completed / not completed |
| GET | `/metrics` | Prometheus metrics (request count and duration) |

Interactive API docs are available at `http://localhost:8000/docs` while the app runs.

## Requirements

- Python 3.9+ (the Docker image in phase 2 will use 3.12)

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Try it:

```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Prepare final project","due_date":"2026-12-20"}'

curl http://localhost:8000/tasks

curl -X PATCH http://localhost:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"completed":true}'
```

## Run tests

```bash
pytest -q
```

Tests use a temporary SQLite file per test, so they never touch `data/`.

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./data/studymate.db` | SQLite file (`sqlite:///relative` or `sqlite:////absolute`) |
| `LOG_LEVEL` | `INFO` | Python log level |

No secrets are needed. Never commit passwords, tokens or keys.

## Logging

Logs use the format `timestamp LEVEL [logger] message`:

- **INFO** – startup, task created, task updated
- **WARNING** – task not found (404), invalid request (422; only field names are logged, never values)
- **ERROR** – unexpected errors, with stack trace in the log; the client only sees `Internal server error`

## Project structure

```
studymate/
├── app/
│   ├── main.py            # FastAPI app, routes, error handlers
│   ├── database.py        # SQLite access
│   ├── models.py          # Pydantic request/response models
│   ├── metrics.py         # Prometheus middleware and /metrics
│   └── logging_config.py
├── tests/
│   ├── conftest.py        # isolated test database fixture
│   └── test_api.py
├── docs/PHASES.md         # phase plan and status
├── requirements.txt
└── pytest.ini
```
