from __future__ import annotations

import uuid
from enum import Enum
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from auth.utils import UserInfo, get_current_user, require_role
from tasks.models import PaginatedTasks, Task, TaskCreate, TaskStatus, TaskUpdate, tasks_db, save_tasks


class SortField(str, Enum):
    title = "title"
    status = "status"


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def _not_found(task_id: str) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail={"error": "NOT_FOUND", "message": f"'{task_id}' id'li task bulunamadı."},
    )


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: UserInfo = Depends(get_current_user),
) -> Task:
    task = Task(
        id=str(uuid.uuid4()),
        title=payload.title,
        description=payload.description,
        status=payload.status,
    )
    tasks_db[task.id] = task
    save_tasks(tasks_db)
    return task


@router.get("", response_model=PaginatedTasks, status_code=status.HTTP_200_OK)
def list_tasks(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    status_filter: Optional[TaskStatus] = Query(None, alias="status", description="pending | completed"),
    search: Optional[str] = Query(None, description="title içinde arama"),
    sort_by: SortField = Query(SortField.title, description="Sıralama alanı"),
    order: SortOrder = Query(SortOrder.asc, description="asc | desc"),
) -> PaginatedTasks:
    all_tasks = list(tasks_db.values())

    # --- Filtreleme ---
    if status_filter is not None:
        all_tasks = [t for t in all_tasks if t.status == status_filter]

    if search:
        all_tasks = [t for t in all_tasks if search.lower() in t.title.lower()]

    # --- Sıralama ---
    all_tasks.sort(
        key=lambda t: getattr(t, sort_by.value).lower() if isinstance(getattr(t, sort_by.value), str) else getattr(t, sort_by.value),
        reverse=(order == SortOrder.desc),
    )

    # --- Sayfalama ---
    total = len(all_tasks)
    start = (page - 1) * limit
    end = start + limit
    return PaginatedTasks(page=page, limit=limit, total=total, items=all_tasks[start:end])


@router.get("/{task_id}", response_model=Task, status_code=status.HTTP_200_OK)
def get_task(
    task_id: str,
) -> Task:
    task = tasks_db.get(task_id)
    if task is None:
        raise _not_found(task_id)
    return task


@router.patch("/{task_id}", response_model=Task, status_code=status.HTTP_200_OK)
def update_task(
    task_id: str,
    payload: TaskUpdate,
    current_user: UserInfo = Depends(get_current_user),
) -> Task:
    task = tasks_db.get(task_id)
    if task is None:
        raise _not_found(task_id)
    updated_data = task.model_dump()
    patch_data = payload.model_dump(exclude_unset=True)
    updated_data.update(patch_data)
    updated_task = Task(**updated_data)
    tasks_db[task_id] = updated_task
    save_tasks(tasks_db)
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: str,
    current_user: UserInfo = Depends(require_role("admin")),
) -> Response:
    if task_id not in tasks_db:
        raise _not_found(task_id)
    del tasks_db[task_id]
    save_tasks(tasks_db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
