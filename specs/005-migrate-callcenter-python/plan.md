# Implementation Plan: Перенесення CallCenter на Python

**Branch**: `005-migrate-callcenter-python` | **Date**: 2026-11-27 | **Spec**: [spec.md](./spec.md)

**Input**: Специфікація функції з `/specs/005-migrate-callcenter-python/spec.md`

## Summary

Перенести наявну Java-поведінку в самодостатній Python-застосунок без зміни сценаріїв задачі 004.
Реалізація зберігатиме класову архітектуру й MVC-межі, використає FastAPI на порту `8080`, стандартний `sqlite3`
у `data/callcenter.db`, `pytest` та статичні файли у каталозі пакета, який приймає FastAPI.
Java-папка буде попередньо переміщена в `legacy-java` і надалі лишиться незмінним джерелом поведінки.

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.14.10

**Primary Dependencies**: FastAPI 0.165.0, Uvicorn 0.54.0, Pydantic 2.14.4, pytest 9.2.0

**Storage**: стандартний `sqlite3`; робоча БД `data/callcenter.db`

**Testing**: pytest з TestClient/httpx; ізольоване тимчасове сховище або in-memory/підстава

**Target Platform**: локальний застосунок для Windows/Linux/macOS через командний рядок

**Project Type**: локальний однопроєктний вебзастосунок MVC

**Performance Goals**: локальний навчальний сценарій; без вимоги до навантаження вище десятків одночасних запитів

**Constraints**: порт `8080`; без зовнішньої БД; без консольного введення даних; статичні файли з legacy Java копіюються байт-у-байт

**Scale/Scope**: наявні доменні класи, три життєві об’єкти простого сценарію, одна таблиця БД, п’ять HTTP-маршрутів

## Constitution Check

План задовольняє обов’язкові принципи:

- Python/pip/pyproject.toml замість Java/Maven.
- FastAPI в одному адаптері сервера; статичні файли розміщені в `src/callcenter/static/`, приймаються `FastAPI` через `StaticFiles`.
- SQLite лише в `SqliteRecordingStore`; робоча БД у `data/callcenter.db`; SQL поза сервісом сховища заборонено.
- MVC збережено: доменні моделі не знають FastAPI чи HTTP; вигляд перетворює лише результат моделі на статус/дані.
- Впровадження залежностей через конструктор і явний композиційний корінь у `main.py`.
- Жодних нових сутностей, таблиць, маршрутів або перевірок.
- Консольне введення й зміна даних відсутні.
- Тестування однією командою `python -m pytest`.

Єдине заплановане порушення відсутнє.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── tasks.md
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
legacy-java/                    # незмінний перенос Java/src і pom.xml
src/callcenter/
├── __init__.py
├── main.py                     # композиційний корінь
├── call.py
├── call_recording.py
├── recording_store.py
├── sqlite_recording_store.py
├── call_center_controller.py
├── call_center_web_view.py
├── call_center_operation_result.py
├── web_server.py
├── fastapi_web_server.py
├── call_center_participant.py
├── client.py
├── operator.py
├── supervisor.py
├── conversation_script.py
├── standard_conversation_script.py
├── quality_evaluation.py
├── conversation_summary.py
├── telephony_service.py
├── email_service.py
└── static/
    ├── index.html
    ├── script.js
    └── style.css
tests/
├── unit/
├── integration/
└── contract/
data/                           # робоча БД, ігнорується Git
docs/
specs/005-migrate-callcenter-python/
```

**Structure Decision**: Обрано один Python-пакет у src-layout із окремими доменними,
контролерними, вьюверними, сервісними й інфраструктурними модулями. Це зберігає наявні
Java-ролі без додаткових класів предметної області.

## Пост-дизайн перевірка конституції

- Повторна перевірка проходить: усі моделі та протоколи описані без зв’язку з FastAPI/HTTP.
- Контролер і вигляд мають окремі ролі й не містять SQL.
- FastAPI зосереджено в одному адаптері; статичні ресурси приймаються ним через `StaticFiles`.
- SQLite реалізовано стандартним модулем і робочим шляхом `data/callcenter.db`.
- Консольні сценарії даних не плануються; нових сутностей і маршрутів немає.

## Complexity Tracking

Порушень конституції немає. Додаткові рівні абстракції не заплановано.
