# Модель даних

## CallRecording

- **Поля**:
  - `recording_id: str`, непорожній після trim.
  - `duration: int`, невід’ємний.
  - `created_at: datetime`, коректний ISO-8601 рядок.
- **Правила**:
  - Відсутній або порожній `recording_id` → предметна `Invalid`-відмова.
  - Від’ємна, дробова або нечислова `duration` → предметна відмова.
  - Відсутній або некоректний `created_at` → предметна відмова.
- **Унікальність**: за `recording_id`, перевіряється сховищем і модельним дубль-правилом.

## RecordingStore

- Протокол: `find_all`, `find_by_id`, `insert`, `update`, `delete`, сумісний `save`.
- Жодних предметних правил у протоколі чи транспортному адаптері.

## SqliteRecordingStore

- Єдине місце SQL-запитів.
- Таблиця `call_recordings(recordingId TEXT PRIMARY KEY, duration INTEGER NOT NULL, createdAt TEXT NOT NULL)`.
- Робоча БД: `data/callcenter.db`.
- Помилки читання/збереження/видалення не маскуються успіхом.

## Call

- **Поля**: `call_id`, `client`, `operator`, `telephony_service`, `state`, `recording`, `recordings`,
  `quality_evaluation`, `summary`, `recording_store`.
- **Стан**: початковий `NewRequest`.
- **Допустимі заборони змін**: `RequestRejected`, `CallFailed`, `QualityEvaluated`, `SummarySent`,
  або недоступний оператор.
- **Операції**: читання всіх записів, додавання, виправлення, видалення.
- **Перевага перевірки**: для update/delete відсутній запис повертає `NOT_FOUND`
  раніше перевірки забороненого стану.

## CallCenterOperationResult

- Носій предметного результату без HTTP-типів:
  `success`, `message`, `type`, `recordings`, `recording`.
- `Type`: `SUCCESS`, `INVALID`, `CONFLICT`, `NOT_FOUND`, `STORAGE_ERROR`.

## Решта доменних класів

Переносяться як окремі класи Python з їхніми наявними Java-відповідальностями:
`CallCenterParticipant`, `Client`, `Operator`, `Supervisor`, `ConversationScript`,
`StandardConversationScript`, `QualityEvaluation`, `ConversationSummary`,
`TelephonyService`, `EmailService`, `CallCenterOperationResult`.
