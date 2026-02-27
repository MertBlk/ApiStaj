from __future__ import annotations

import json
from pathlib import Path
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

DB_FILE = Path(__file__).parent / "tasks_data.json"


class TaskStatus(str, Enum):
    pending = "pending"
    completed = "completed"
    ok = "ok"   


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    status: TaskStatus = Field(TaskStatus.pending)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[TaskStatus] = None


class Task(BaseModel):
    id: str
    title: str
    description: Optional[str]
    status: TaskStatus


class PaginatedTasks(BaseModel):
    page: int
    limit: int
    total: int
    items: list[Task]


# ---------------------------------------------------------------------------
# JSON kalıcılık fonksiyonları
# ---------------------------------------------------------------------------

def load_tasks() -> dict[str, "Task"]:
    """Uygulama başlarken JSON dosyasından verileri yükler."""
    if not DB_FILE.exists():
        return {}
    try:
        raw = json.loads(DB_FILE.read_text(encoding="utf-8"))
        return {k: Task(**v) for k, v in raw.items()}
    except Exception:
        return {}


def save_tasks(db: dict[str, "Task"]) -> None:
    """Her değişiklikte JSON dosyasına yazar."""
    DB_FILE.write_text(
        json.dumps({k: v.model_dump() for k, v in db.items()}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


# In-memory store — başlangıçta JSON'dan yüklenir
tasks_db: dict[str, Task] = load_tasks()
