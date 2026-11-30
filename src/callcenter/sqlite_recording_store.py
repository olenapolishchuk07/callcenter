from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

from .call_recording import CallRecording


class SqliteRecordingStore:
    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.ensure_schema()

    def ensure_schema(self) -> None:
        try:
            self.connection.execute(
                "CREATE TABLE IF NOT EXISTS call_recordings "
                "(recordingId TEXT PRIMARY KEY, duration INTEGER NOT NULL, createdAt TEXT NOT NULL)"
            )
            self.connection.commit()
        except sqlite3.Error as exc:
            raise RuntimeError("Помилка підключення до бази даних SQLite: " + str(exc)) from exc

    def find_all(self) -> list[CallRecording]:
        try:
            rows = self.connection.execute(
                "SELECT recordingId, duration, createdAt FROM call_recordings ORDER BY recordingId"
            ).fetchall()
            return [
                CallRecording(row["recordingId"], row["duration"], datetime.fromisoformat(row["createdAt"]))
                for row in rows
            ]
        except (sqlite3.Error, ValueError, RuntimeError) as exc:
            raise RuntimeError("Помилка читання даних із SQLite: " + str(exc)) from exc

    def find_by_id(self, recording_id: str) -> CallRecording | None:
        try:
            row = self.connection.execute(
                "SELECT recordingId, duration, createdAt FROM call_recordings WHERE recordingId = ?",
                (recording_id,),
            ).fetchone()
            if row is None:
                return None
            return CallRecording(row["recordingId"], row["duration"], datetime.fromisoformat(row["createdAt"]))
        except (sqlite3.Error, ValueError, RuntimeError) as exc:
            raise RuntimeError("Помилка читання даних із SQLite: " + str(exc)) from exc

    def insert(self, recording: CallRecording) -> None:
        if recording is None:
            raise ValueError("Запис розмови не може бути відсутнім.")
        try:
            self.connection.execute(
                "INSERT INTO call_recordings (recordingId, duration, createdAt) VALUES (?, ?, ?)",
                (recording.recording_id, recording.duration, recording.created_at.isoformat()),
            )
            self.connection.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError("Запис із таким recordingId вже існує.") from exc
        except sqlite3.Error as exc:
            raise RuntimeError("Помилка збереження даних у SQLite: " + str(exc)) from exc

    def update(self, recording: CallRecording) -> None:
        if recording is None:
            raise ValueError("Запис розмови не може бути відсутнім.")
        try:
            cursor = self.connection.execute(
                "UPDATE call_recordings SET duration = ?, createdAt = ? WHERE recordingId = ?",
                (recording.duration, recording.created_at.isoformat(), recording.recording_id),
            )
            self.connection.commit()
            if cursor.rowcount == 0:
                raise ValueError("Запис для оновлення не знайдено.")
        except ValueError:
            raise
        except sqlite3.Error as exc:
            raise RuntimeError("Помилка збереження даних у SQLite: " + str(exc)) from exc

    def delete(self, recording_id: str) -> bool:
        try:
            cursor = self.connection.execute(
                "DELETE FROM call_recordings WHERE recordingId = ?", (recording_id,)
            )
            self.connection.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as exc:
            raise RuntimeError("Помилка видалення даних із SQLite: " + str(exc)) from exc

    def save(self, recording: CallRecording) -> None:
        self.insert(recording)

    def close(self) -> None:
        self.connection.close()
