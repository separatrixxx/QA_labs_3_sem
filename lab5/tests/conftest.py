from collections.abc import Callable, Iterator
from socket import AF_INET, SOCK_STREAM, socket
from threading import Thread
from time import monotonic, sleep
from typing import Any
from uuid import UUID

import pytest
import uvicorn

from api_tests.endpoints import TasksApi
from api_tests.factories import make_task
from api_tests.models import TaskResponse
from api_tests.transport import HttpClient
from lab_service import create_app


@pytest.fixture(scope="session")
def service_url() -> Iterator[str]:
    with socket(AF_INET, SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config(create_app(), log_level="error", access_log=False, ws="none")
        )
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            deadline = monotonic() + 5
            while not server.started and thread.is_alive() and monotonic() < deadline:
                sleep(0.01)
            if not server.started:
                raise RuntimeError("Учебный HTTP-сервис не запустился")
            yield f"http://127.0.0.1:{port}"
        finally:
            server.should_exit = True
            thread.join(timeout=5)
            if thread.is_alive():
                raise RuntimeError("Учебный HTTP-сервис не завершился")


@pytest.fixture(scope="session")
def http_client(service_url: str) -> Iterator[HttpClient]:
    client = HttpClient(service_url)
    try:
        yield client
    finally:
        client.close()


@pytest.fixture(scope="session")
def tasks(http_client: HttpClient) -> Iterator[TasksApi]:
    api = TasksApi(http_client)
    yield api
    final_list = api.list()
    assert final_list.status_code == 200
    assert final_list.json() == [], "В сервисе остались тестовые задачи"


@pytest.fixture
def task_data(tasks: TasksApi) -> Iterator[Callable[..., dict[str, Any]]]:
    references: list[str] = []

    def build(**overrides: Any) -> dict[str, Any]:
        payload = make_task(**overrides)
        references.append(payload["reference"])
        return payload

    yield build
    cleanup_errors: list[str] = []
    for reference in references:
        response = tasks.list(reference=reference)
        if response.status_code != 200:
            cleanup_errors.append(f"{reference}: список вернул {response.status_code}")
            continue
        for item in response.json():
            if item.get("reference") != reference:
                cleanup_errors.append(f"{reference}: API вернул чужую задачу")
                continue
            removed = tasks.delete(UUID(item["id"]))
            if removed.status_code not in (204, 404):
                cleanup_errors.append(f"{item['id']}: удаление вернуло {removed.status_code}")
    if cleanup_errors:
        raise AssertionError("Ошибки очистки: " + ", ".join(cleanup_errors))


@pytest.fixture
def stored_task(tasks, task_data) -> TaskResponse:
    response = tasks.create(task_data())
    if response.status_code != 201:
        pytest.fail(f"Не удалось создать предусловие: {response.status_code} {response.text}")
    return TaskResponse.model_validate(response.json())
