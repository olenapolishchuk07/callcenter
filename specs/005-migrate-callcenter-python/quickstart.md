# Quickstart: перевірка перенесення

## Передумови

- Python 3.14.10 у `PATH`.
- pip.
- Робочий каталог — корінь репозиторію.
- Java/Maven не потрібні.

## Встановлення

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

## Повний набір тестів

```powershell
python -m pytest
```

Очікувано: усі unit-, integration- і contract-тести проходять без доступу до робочої БД.
Тести сховища використовують тимчасове сховище; тести моделі — підставу `RecordingStore`.

## Запуск сервера

```powershell
python -m callcenter
```

Очікувано: сервер запускається одразу на `http://localhost:8080/`, створює порожню
`data/callcenter.db`, якщо її немає, і не копіює дані з Java або target-бази.

## Ручна перевірка

1. Відкрити `http://localhost:8080/`.
2. Підтвердити порожню таблицю при першому запуску.
3. Додати запис із непорожнім `recordingId`, невід’ємним `duration` і ISO-8601 `createdAt`.
4. Перечитати `/api/CallCenter`, виправити наявний запис і видалити його.
5. Перевірити дубль `409`, відсутній update/delete `404`, некоректне JSON-тело `400`
   та помилку сховища `500` із підставою або ізольованою БД.

Для точних тіл і статусів дивись [контракт HTTP](./contracts/http-api.md);
правила предметної моделі — [модель даних](./data-model.md).
