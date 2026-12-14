from typing import Any
from uuid import UUID

import allure
from requests import Response

from api_tests.transport import HttpClient


class TasksApi:
    def __init__(self, client: HttpClient):
        self.client = client

    @allure.step("Создать задачу")
    def create(self, payload: dict[str, Any]) -> Response:
        return self.client.request("POST", "/tasks", json=payload)

    @allure.step("Получить список задач")
    def list(self, *, status: str | None = None, reference: str | None = None) -> Response:
        return self.client.request(
            "GET", "/tasks", params={"status": status, "reference": reference}
        )

    @allure.step("Получить задачу {task_id}")
    def get(self, task_id: UUID) -> Response:
        return self.client.request("GET", f"/tasks/{task_id}")

    @allure.step("Заменить задачу {task_id}")
    def replace(self, task_id: UUID, payload: dict[str, Any]) -> Response:
        return self.client.request("PUT", f"/tasks/{task_id}", json=payload)

    @allure.step("Удалить задачу {task_id}")
    def delete(self, task_id: UUID) -> Response:
        return self.client.request("DELETE", f"/tasks/{task_id}")
