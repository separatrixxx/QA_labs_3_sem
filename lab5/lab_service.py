from typing import Literal
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field


TaskStatus = Literal["open", "done"]


class TaskWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reference: UUID
    title: str = Field(min_length=1, max_length=80)
    status: TaskStatus
    priority: int = Field(strict=True, ge=1, le=5)


class Task(TaskWrite):
    id: UUID


def create_app() -> FastAPI:
    app = FastAPI(title="Учебный REST API задач")
    tasks: dict[UUID, Task] = {}

    def find_task(task_id: UUID) -> Task:
        task = tasks.get(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return task

    @app.post("/tasks", response_model=Task, status_code=201)
    async def create_task(payload: TaskWrite, response: Response) -> Task:
        task = Task(id=uuid4(), **payload.model_dump())
        tasks[task.id] = task
        response.headers["Location"] = f"/tasks/{task.id}"
        return task

    @app.get("/tasks", response_model=list[Task])
    async def list_tasks(
        status: TaskStatus | None = None,
        reference: UUID | None = None,
    ) -> list[Task]:
        return [
            task
            for task in tasks.values()
            if (status is None or task.status == status)
            and (reference is None or task.reference == reference)
        ]

    @app.get("/tasks/{task_id}", response_model=Task)
    async def get_task(task_id: UUID) -> Task:
        return find_task(task_id)

    @app.put("/tasks/{task_id}", response_model=Task)
    async def replace_task(task_id: UUID, payload: TaskWrite) -> Task:
        find_task(task_id)
        updated = Task(id=task_id, **payload.model_dump())
        tasks[task_id] = updated
        return updated

    @app.delete("/tasks/{task_id}", status_code=204)
    async def delete_task(task_id: UUID) -> Response:
        find_task(task_id)
        del tasks[task_id]
        return Response(status_code=204)

    return app
