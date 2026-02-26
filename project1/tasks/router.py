from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from auth.utils import UserInfo, get_current_user, require_role
from tasks.models import PaginatedTasks, Task, TaskCreate, TaskUpdate, tasks_db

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
    return task


@router.get("", response_model=PaginatedTasks, status_code=status.HTTP_200_OK)
def list_tasks(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    current_user: UserInfo = Depends(get_current_user),
) -> PaginatedTasks:
    all_tasks = list(tasks_db.values())
    total = len(all_tasks)
    start = (page - 1) * limit
    end = start + limit
    return PaginatedTasks(page=page, limit=limit, total=total, items=all_tasks[start:end])


@router.get("/{task_id}", response_model=Task, status_code=status.HTTP_200_OK)
def get_task(
    task_id: str,
    current_user: UserInfo = Depends(get_current_user),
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
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: str,
    current_user: UserInfo = Depends(require_role("admin")),
) -> Response:
    if task_id not in tasks_db:
        raise _not_found(task_id)
    del tasks_db[task_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
