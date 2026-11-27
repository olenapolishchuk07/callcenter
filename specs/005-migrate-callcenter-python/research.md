# Research: Перенесення CallCenter на Python

## Python і пакетування

- **Decision**: Використати Python 3.14.10 і мінімальний `pyproject.toml` із менеджером пакетів `pip`.
- **Rationale**: На дату планування 3.14.10 є актуальною стабільною підтримуваною лінією; середовище проєкту вже має Python 3.14.
  Для навчального застосунку достатньо `pip` і PEP 621 metadata без менеджера середовища.
- **Alternatives considered**: Python 3.13.18 як сумісна довша гілка без формального LTS; Python 3.15.2 як новішу лінію,
  але без потреби для міграції.

## FastAPI та сервер

- **Decision**: FastAPI 0.165.0 з Uvicorn 0.54.0 для локального сервера на порту `8080`.
- **Rationale**: FastAPI дозволено конституцією, а Uvicorn є стандартним ASGI-сервером.
- **Alternatives considered**: Flask/Django відкинуті технологічними обмеженнями; окремий сервер для фронтенду створив би зайву складність.

## Транспортні дані

- **Decision**: Pydantic 2.14.4 використати тільки для Pydantic-моделей і перевірки типів JSON-транспорту.
  Доменні правила залишити в `CallRecording`, `Call` і контролері.
- **Rationale**: Pydantic інтегрується з FastAPI й чітко розділяє типи транспорту й предметні правила.
- **Alternatives considered**: Ручний `json.loads` відкинутий через прогалини декларативної перевірки FastAPI.

## Тестування

- **Decision**: pytest 9.2.0 і httpx 0.29.0 для ASGI-контрактів і маршрутизації.
- **Rationale**: pytest обов’язковий конституцією; httpx підтримує `TestClient` FastAPI й ізольовані HTTP-тести.
- **Alternatives considered**: unittest не задовольняє вимогу pytest; мережеві сокети не потрібні у unit/contract suite.

## SQLite

- **Decision**: стандартний модуль `sqlite3`; робоча БД `data/callcenter.db`; композиційний корінь створює каталог `data/`.
  У тестах передавати тимчасовий шлях або підставне сховище.
- **Rationale**: Конкретно дозволено конституцією й усуває зовнішню інфраструктуру.
- **Alternatives considered**: SQLAlchemy відкинуто як невимагану залежність і порушення локалізації SQL у модулі сховища.

## Статичні файли

- **Decision**: Без змін скопіювати `index.html`, `script.js`, `style.css` у `src/callcenter/static/` і віддавати
  через `Starlette StaticFiles`, який приймає FastAPI.
- **Rationale**: Це стандартне прийнятне місце для статичних ресурсів FastAPI/Starlette.
- **Alternatives considered**: Зовнішній каталог `public/` і окремий сервер відкинуті як менш переношувані та зайві.

## Архітектурне відображення Java → Python

- **Decision**: Зберегти PascalCase-класи й повні наявні ролі, модулі й назви методів писати snake_case.
- **Rationale**: Специфікація вимагає повну 1:1 відповідність і Python-конвенції.
- **Alternatives considered**: Перейменування або об’єднання доменних класів відкинуте як порушення 1:1.
