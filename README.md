# API - fastapi-todos

Demo project for building an API with [FastAPI](https://fastapi.tiangolo.com/).

## Stack

- [FastAPI](https://fastapi.tiangolo.com/)
- [Pydantic](https://docs.pydantic.dev/)
- [Uvicorn](https://www.uvicorn.org/) / [Gunicorn](https://gunicorn.org/)
- [SQLite](https://docs.python.org/3/library/sqlite3.html) (todos persistence)
- [HTTPX](https://www.python-httpx.org/) (Open Library books client)
- [HTTPX2](https://pypi.org/project/httpx2/) (used by Starlette's `TestClient` in tests)
- Standard library `logging` (structured JSON output)
- [uv](https://docs.astral.sh/uv/) (package management)

## Building

- Install uv: https://docs.astral.sh/uv/getting-started/installation/
- Install Python 3.14: `uv python install 3.14`
- Clone the repo
- Install, test, and lint: `make build`
- Tests only: `make test`

## Running APIs

- After build: `make app`
- OpenAPI docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Architecture

`src/fastapi_todos/main.py` configures JSON logging, mounts the two routers,
and exposes the health check. Each feature keeps its
HTTP handlers in `routers.py` and its Pydantic schemas in `models.py`.

| Request | Behavior |
|---------|----------|
| `POST /todos/` | Create a todo and return its generated ID (201) |
| `GET /todos/{todo_id}` | Read one todo (200) |
| `PUT /todos/{todo_id}` | Replace a todo (200). Omitted optional fields reset to their defaults |
| `DELETE /todos/{todo_id}` | Delete a todo (204) |
| `GET /books/{isbn}` | Look up a book through Open Library |
| `GET /health` | Return `{"status":"ok"}` without checking storage or Open Library |

### Todo storage

Try creating a todo, then use the returned `todo_id` in a GET request.

```bash
curl -X POST http://127.0.0.1:8000/todos/ -H 'Content-Type: application/json' -d '{"name":"Read a book"}'
```

FastAPI validates the body against `TodoItemIn`. A nonempty name is required.
The description defaults to null and completed defaults to false. The router
calls `TodoDB` in `todos/db.py`, which creates the SQLite table when the
router loads. SQLite assigns positive integer IDs. Missing IDs return 404.

FastAPI runs the synchronous todo handlers in its worker thread pool.
Each operation opens a short-lived connection to `todos.sqlite3` in the
working directory. Writes commit on success and roll back on failure.
SQLite serializes writes across workers sharing the same local file.

The application needs a writable directory. If upgrading from the JSON
version, keep a backup of `db.json`. Existing JSON records are not imported
automatically.

### Book lookup

`books/api.py` sends an asynchronous HTTPX request to Open Library with a
10-second timeout per network operation. It extracts the matching ISBN
entry and the router validates it against `Book`. Books are never stored.
A missing ISBN returns 404. Upstream HTTP errors, connection failures and
invalid responses return 502. Timeouts return 504.
Tests use RESPX to simulate Open Library without network access.

## Running in Docker

- Base image: `python:3.14-slim` (multi-stage with uv)
- Build: `docker build -t fastapi/todos .`
- Run: `docker run --name todos-container -p 8000:8000 --rm -d fastapi/todos`

## Configuration

- Gunicorn: `gunicorn.conf.py` (bind, workers, timeouts; env overrides)
- Logging: `src/fastapi_todos/custom_logging.py` (stdlib `logging` with a JSON formatter)
- Useful env vars: `PORT`, `LOG_LEVEL`, `WEB_CONCURRENCY`, `WORKERS_PER_CORE`, `TIMEOUT`

## Kubernetes

The sample uses one replica because each pod has its own database file.
Removing the container or replacing the pod discards its todos. Use shared
database storage before scaling to multiple replicas.

Requires working `minikube` and `kubectl`.

```bash
minikube start
eval $(minikube -p minikube docker-env)
docker build -t fastapi/todos .
kubectl apply -f deployments/k8s/deployments.yaml
kubectl apply -f deployments/k8s/service.yaml
minikube service --url fastapi-todos-svc
```

Open `<URL>/docs` for Swagger UI.
