# Лабораторная работа 5

Тесты учебного REST API для задач. Сервер запускается фикстурой pytest на локальном адресе 127.0.0.1 и временном порту. Задачи хранятся в памяти. После каждого теста фикстура удаляет его данные, перед остановкой сервера проверяется пустой список.

## Запуск

Выполнять из этой папки. Для проекта использован Python 3.12.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest --setup-show -q
```

## Allure

Для повторной генерации отчёта нужен Node.js. Эта команда записывает новый прогон во временную папку.

```bash
qa_run_dir="$(mktemp -d)"
.venv/bin/python -m pytest -q --alluredir "$qa_run_dir/allure-results"
npx --yes allure@3.34.1 generate "$qa_run_dir/allure-results" --config allurerc.json --output "$qa_run_dir/allure-report"
```

Готовый HTML открывается из папки `allure-report` этого прогона. Уже проверенный прогон приложен к работе.

- [Отчёт в Word](report.docx)
- [Отчёт Allure](artifacts/allure-report/index.html)
- [Вывод pytest](artifacts/pytest.txt)
- [Порядок фикстур](artifacts/setup-show.txt)
