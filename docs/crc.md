# CRC-картки перенесених класів

| Клас | Обов'язки | Співвиконавці |
|---|---|---|
| `CallCenterParticipant` | Базові дані й перевірка учасника кол-центру | `Client`, `Operator`, `Supervisor` |
| `Client` | Представляє клієнта | `CallCenterParticipant` |
| `Operator` | Представляє оператора й доступність | `CallCenterParticipant`, `Call` |
| `Supervisor` | Представляє керівника якості | `CallCenterParticipant`, `QualityEvaluation` |
| `ConversationScript` | Протокол сценарію розмови | `StandardConversationScript` |
| `StandardConversationScript` | Стандартні репліки сценарію | `ConversationScript` |
| `Call` | Доменні правила дзвінка й змін записів | `Client`, `Operator`, `TelephonyService`, `RecordingStore` |
| `CallRecording` | Дані й предметна перевірка запису | `Call`, `SqliteRecordingStore` |
| `CallCenterOperationResult` | Типізований предметний результат | `Call`, `CallCenterController`, `CallCenterWebView` |
| `RecordingStore` | Протокол читання і зміни записів | `Call`, `SqliteRecordingStore` |
| `SqliteRecordingStore` | SQLite CRUD і локалізація SQL | `RecordingStore`, `CallRecording` |
| `CallCenterController` | Координує виклики предметної моделі | `Call`, `CallRecording`, `CallCenterOperationResult` |
| `CallCenterWebView` | Перетворює предметний результат на HTTP-відповідь | `CallCenterOperationResult` |
| `WebServer` | Протокол запуску адаптера сервера | `FastAPIWebServer` |
| `FastAPIWebServer` | Маршрути, JSON і віддача статичних файлів | FastAPI, `CallCenterController`, `CallCenterWebView` |
| `QualityEvaluation` | Дані й перевірка оцінки якості | `Call`, `Supervisor` |
| `ConversationSummary` | Дані підсумку розмови | `Call`, `EmailService` |
| `TelephonyService` | Симуляція початку й завершення дзвінка | `Call` |
| `EmailService` | Симуляція надсилання підсумку | `ConversationSummary`, `Client` |
