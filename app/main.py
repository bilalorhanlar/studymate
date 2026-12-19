import logging
import sqlite3
from contextlib import asynccontextmanager
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import database
from app.logging_config import setup_logging
from app.metrics import metrics_endpoint, metrics_middleware
from app.models import Task, TaskCreate, TaskStatusUpdate

setup_logging()
logger = logging.getLogger("studymate")


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    logger.info("StudyMate API started, database at %s", database.get_db_path())
    yield
    logger.info("StudyMate API shutting down")


app = FastAPI(title="StudyMate", version="0.1.0", lifespan=lifespan)
app.middleware("http")(metrics_middleware)


@app.exception_handler(RequestValidationError)
async def log_validation_error(request: Request, exc: RequestValidationError):
    # Only field locations are logged, never the submitted values.
    fields = [".".join(str(p) for p in err.get("loc", ())) for err in exc.errors()]
    logger.warning("Invalid request %s %s fields=%s", request.method, request.url.path, fields)
    return await request_validation_exception_handler(request, exc)


@app.exception_handler(Exception)
async def log_unexpected_error(request: Request, exc: Exception):
    logger.error("Unexpected error on %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/tasks", response_model=List[Task])
def list_tasks(conn: sqlite3.Connection = Depends(database.get_connection)):
    return database.list_tasks(conn)


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(payload: TaskCreate, conn: sqlite3.Connection = Depends(database.get_connection)):
    task = database.create_task(conn, payload.title, payload.due_date.isoformat())
    logger.info("Task created id=%s", task["id"])
    return task


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    conn: sqlite3.Connection = Depends(database.get_connection),
):
    task = database.set_completed(conn, task_id, payload.completed)
    if task is None:
        logger.warning("Task not found id=%s", task_id)
        raise HTTPException(status_code=404, detail="Task not found")
    logger.info("Task updated id=%s completed=%s", task_id, payload.completed)
    return task


app.add_api_route("/metrics", metrics_endpoint, methods=["GET"], include_in_schema=False)
