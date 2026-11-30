from __future__ import annotations

from datetime import datetime
from numbers import Integral, Real


class CallRecording:
    def __init__(self, recording_id: str | None, duration: object, created_at: datetime | str | None):
        if recording_id is None or not str(recording_id).strip():
            raise ValueError("Ідентифікатор запису є обов'язковим.")

        if isinstance(duration, bool):
            raise ValueError("Тривалість запису має бути невід'ємною.")
        if isinstance(duration, Integral):
            value = int(duration)
            if value < 0:
                raise ValueError("Тривалість запису не може бути від'ємною.")
        elif isinstance(duration, Real):
            numeric = float(duration)
            if numeric < 0:
                raise ValueError("Тривалість запису не може бути від'ємною.")
            if not numeric.is_integer():
                raise ValueError("Тривалість запису має бути невід'ємною.")
            value = int(numeric)
        else:
            raise ValueError("Тривалість запису має бути невід'ємною.")
        if value < -(2**31) or value > 2**31 - 1:
            raise ValueError("Тривалість запису має бути невід'ємною.")

        if created_at is None:
            raise ValueError("Дата й час створення є обов'язковими.")
        if isinstance(created_at, datetime):
            parsed = created_at
        else:
            text = str(created_at).strip()
            if not text:
                raise ValueError("Дата й час створення є обов'язковими.")
            try:
                parsed = datetime.fromisoformat(text)
            except (TypeError, ValueError) as exc:
                raise ValueError("Дата й час створення мають бути коректним ISO-8601 рядком.") from exc

        self.recording_id = str(recording_id).strip()
        self.duration = value
        self.created_at = parsed

    def listen(self) -> str:
        return f"запис {self.recording_id} доступний для прослуховування"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CallRecording):
            return NotImplemented
        return (self.recording_id, self.duration, self.created_at) == (
            other.recording_id,
            other.duration,
            other.created_at,
        )
