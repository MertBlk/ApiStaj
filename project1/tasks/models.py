from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    pending = "pending"
    completed = "completed"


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


# In-memory store
tasks_db: dict[str, Task] = {}
