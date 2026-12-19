import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, List, Optional

DEFAULT_DATABASE_URL = "sqlite:///./data/studymate.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    due_date TEXT NOT NULL,
    completed INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
)
"""


def get_db_path() -> Path:
    """Turn DATABASE_URL (sqlite:///relative or sqlite:////absolute) into a file path."""
    url = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    prefix = "sqlite:///"
    if not url.startswith(prefix):
        raise ValueError("Only sqlite:/// URLs are supported, got: %s" % url)
    return Path(url[len(prefix):])


def connect() -> sqlite3.Connection:
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = connect()
    try:
        conn.execute(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def get_connection() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency: one connection per request."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "due_date": row["due_date"],
        "completed": bool(row["completed"]),
        "created_at": row["created_at"],
    }


def list_tasks(conn: sqlite3.Connection) -> List[dict]:
    rows = conn.execute("SELECT * FROM tasks ORDER BY due_date, id").fetchall()
    return [_row_to_dict(r) for r in rows]


def get_task(conn: sqlite3.Connection, task_id: int) -> Optional[dict]:
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return _row_to_dict(row) if row else None


def create_task(conn: sqlite3.Connection, title: str, due_date: str) -> dict:
    created_at = datetime.now(timezone.utc).isoformat()
    cur = conn.execute(
        "INSERT INTO tasks (title, due_date, completed, created_at) VALUES (?, ?, 0, ?)",
        (title, due_date, created_at),
    )
    conn.commit()
    return get_task(conn, cur.lastrowid)


def set_completed(conn: sqlite3.Connection, task_id: int, completed: bool) -> Optional[dict]:
    cur = conn.execute(
        "UPDATE tasks SET completed = ? WHERE id = ?", (int(completed), task_id)
    )
    conn.commit()
    if cur.rowcount == 0:
        return None
    return get_task(conn, task_id)
