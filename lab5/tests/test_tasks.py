from uuid import UUID, uuid4

import allure
import pytest

from api_tests.models import TaskResponse


@allure.feature("Учебный REST API задач")
class TestTasks:
    @allure.title("Создание задачи возвращает данные и адрес ресурса")
    def test_create_task(self, tasks, task_data):
        payload = task_data()
        response = tasks.create(payload)

        assert response.status_code == 201
        created = TaskResponse.model_validate(response.json())
        assert created.reference == UUID(payload["reference"])
        assert created.title == payload["title"]
        assert created.status == "open"
        assert created.priority == 3
        assert response.headers["Location"] == f"/tasks/{created.id}"

    @allure.title("Созданная задача доступна по идентификатору")
    def test_get_created_task(self, tasks, stored_task):
        response = tasks.get(stored_task.id)

        assert response.status_code == 200
        assert TaskResponse.model_validate(response.json()) == stored_task

    @allure.title("Созданная задача присутствует в общем списке")
    def test_list_contains_created_task(self, tasks, stored_task):
        response = tasks.list()

        assert response.status_code == 200
        items = [TaskResponse.model_validate(item) for item in response.json()]
        assert stored_task in items

    @allure.title("Фильтр по статусу возвращает только подходящие задачи")
    @pytest.mark.parametrize("status", ["open", "done"])
    def test_filter_by_status(self, tasks, task_data, status):
        open_response = tasks.create(task_data(status="open"))
        done_response = tasks.create(task_data(status="done"))
        assert open_response.status_code == done_response.status_code == 201
        open_task = TaskResponse.model_validate(open_response.json())
        done_task = TaskResponse.model_validate(done_response.json())

        response = tasks.list(status=status)

        assert response.status_code == 200
        actual = [TaskResponse.model_validate(item) for item in response.json()]
        actual_ids = {item.id for item in actual}
        expected_id = {"open": open_task.id, "done": done_task.id}[status]
        other_id = {"open": done_task.id, "done": open_task.id}[status]
        assert expected_id in actual_ids
        assert other_id not in actual_ids
        assert all(item.status == status for item in actual)

    @allure.title("Замена сохраняет новый набор полей по прежнему идентификатору")
    def test_replace_task(self, tasks, stored_task):
        payload = {
            "reference": str(stored_task.reference),
            "title": stored_task.title + " обновлена",
            "status": "done",
            "priority": 4,
        }
        response = tasks.replace(stored_task.id, payload)

        assert response.status_code == 200
        updated = TaskResponse.model_validate(response.json())
        assert updated.id == stored_task.id
        assert updated.reference == stored_task.reference
        assert updated.title == payload["title"]
        assert (updated.status, updated.priority) == ("done", 4)
        later = tasks.get(stored_task.id)
        assert later.status_code == 200
        assert TaskResponse.model_validate(later.json()) == updated

    @allure.title("Удалённая задача исчезает из списка и недоступна по ID")
    def test_delete_task(self, tasks, stored_task):
        response = tasks.delete(stored_task.id)

        assert response.status_code == 204
        assert response.content == b""
        assert tasks.get(stored_task.id).status_code == 404
        listing = tasks.list()
        assert listing.status_code == 200
        assert str(stored_task.id) not in {item["id"] for item in listing.json()}

    @allure.title("Чтение отсутствующей задачи возвращает 404")
    def test_get_unknown_task(self, tasks):
        assert tasks.get(uuid4()).status_code == 404

    @allure.title("Замена по отсутствующему ID возвращает 404")
    def test_replace_unknown_task(self, tasks, task_data):
        payload = task_data()

        assert tasks.replace(uuid4(), payload).status_code == 404

    @allure.title("Удаление по отсутствующему ID возвращает 404")
    def test_delete_unknown_task(self, tasks):
        assert tasks.delete(uuid4()).status_code == 404

    @allure.title("Допустимый приоритет сохраняется в созданной задаче")
    @pytest.mark.parametrize("priority", [1, 3, 5], ids=["lower", "inside", "upper"])
    def test_priority_bounds(self, tasks, task_data, priority):
        response = tasks.create(task_data(priority=priority))

        assert response.status_code == 201
        assert TaskResponse.model_validate(response.json()).priority == priority

    @allure.title("Некорректный приоритет отклоняется")
    @pytest.mark.parametrize("priority", [0, 6, "3"], ids=["below", "above", "wrong-type"])
    def test_invalid_priority(self, tasks, task_data, priority):
        response = tasks.create(task_data(priority=priority))

        assert response.status_code == 422
        assert any(error["loc"] == ["body", "priority"] for error in response.json()["detail"])

    @allure.title("Пустой или слишком длинный заголовок отклоняется")
    @pytest.mark.parametrize("title", ["", "я" * 81], ids=["empty", "over-limit"])
    def test_invalid_title(self, tasks, task_data, title):
        response = tasks.create(task_data(title=title))

        assert response.status_code == 422
        assert any(error["loc"] == ["body", "title"] for error in response.json()["detail"])

    @allure.title("Недопустимый статус фильтра отклоняется")
    def test_list_rejects_unknown_status(self, tasks):
        response = tasks.list(status="archived")

        assert response.status_code == 422
        assert any(error["loc"] == ["query", "status"] for error in response.json()["detail"])
