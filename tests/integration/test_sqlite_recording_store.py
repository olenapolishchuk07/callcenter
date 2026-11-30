from datetime import datetime

from callcenter.call_recording import CallRecording
from callcenter.sqlite_recording_store import SqliteRecordingStore


def test_sqlite_crud(tmp_path):
    store = SqliteRecordingStore(tmp_path / "test.db")
    try:
        assert store.find_all() == []
        recording = CallRecording("R1", 30, "2026-11-29T12:00:00")
        store.insert(recording)
        assert store.find_by_id("R1") == recording

        updated = CallRecording("R1", 45, "2026-11-29T13:00:00")
        store.update(updated)
        assert store.find_by_id("R1").duration == 45
        assert store.delete("R1")
        assert store.find_by_id("R1") is None
    finally:
        store.close()
