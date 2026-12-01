import pytest

from callcenter.call import Call
from callcenter.call_recording import CallRecording
from callcenter.call_center_operation_result import OperationType
from callcenter.client import Client
from callcenter.operator import Operator
from callcenter.telephony_service import TelephonyService


class FakeStore:
    def __init__(self):
        self.items = {}

    def find_all(self):
        return list(self.items.values())

    def find_by_id(self, recording_id):
        return self.items.get(recording_id)

    def insert(self, recording):
        if recording.recording_id in self.items:
            raise ValueError("Запис із таким recordingId вже існує.")
        self.items[recording.recording_id] = recording

    def update(self, recording):
        if recording.recording_id not in self.items:
            raise ValueError("Запис для оновлення не знайдено.")
        self.items[recording.recording_id] = recording

    def delete(self, recording_id):
        if recording_id not in self.items:
            return False
        del self.items[recording_id]
        return True

    def save(self, recording):
        self.insert(recording)


@pytest.fixture
def call_with_store():
    store = FakeStore()
    call = Call("C1", Client("Клієнт"), Operator("Оператор"), TelephonyService(), store)
    return call, store


def test_add_read_update_delete(call_with_store):
    call, store = call_with_store
    created = CallRecording("R1", 30, "2026-11-29T12:00:00")
    assert call.add_recording(created).success
    assert call.find_all_recordings().recordings == [created]

    updated = CallRecording("R1", 45, "2026-11-29T13:00:00")
    assert call.update_recording("R1", updated).success
    assert store.find_by_id("R1").duration == 45
    assert call.delete_recording("R1").success
    assert store.find_by_id("R1") is None


def test_duplicate_is_conflict(call_with_store):
    call, store = call_with_store
    recording = CallRecording("R1", 30, "2026-11-29T12:00:00")
    call.add_recording(recording)
    result = call.add_recording(recording)
    assert result.type == OperationType.CONFLICT


def test_update_missing_is_not_found_before_forbidden_state(call_with_store):
    call, _ = call_with_store
    call.reject_request()
    recording = CallRecording("missing", 30, "2026-11-29T12:00:00")
    result = call.update_recording("missing", recording)
    assert result.type == OperationType.NOT_FOUND


def test_rejected_change_does_not_mutate_collection(call_with_store):
    call, store = call_with_store
    call.add_recording(CallRecording("R1", 30, "2026-11-29T12:00:00"))
    before = call.get_recordings()
    call.reject_request()
    result = call.delete_recording("R1")
    assert result.type == OperationType.CONFLICT
    assert call.get_recordings() == before


@pytest.mark.parametrize(
    "operation",
    [
        "add",
        "update",
        "delete",
    ],
)
def test_storage_failure_does_not_mutate_collection(call_with_store, operation):
    call, store = call_with_store
    existing = CallRecording("R1", 30, "2026-11-29T12:00:00")
    call.add_recording(existing)
    before = call.get_recordings()

    if operation == "add":
        def fail(*args):
            raise RuntimeError("storage failure")
        store.insert = fail
        result = call.add_recording(CallRecording("R2", 30, "2026-11-29T12:00:00"))
    elif operation == "update":
        def fail(*args):
            raise RuntimeError("storage failure")
        store.update = fail
        result = call.update_recording("R1", CallRecording("R1", 45, "2026-11-29T13:00:00"))
    else:
        def fail(*args):
            raise RuntimeError("storage failure")
        store.delete = fail
        result = call.delete_recording("R1")

    assert result.type == OperationType.STORAGE_ERROR
    assert call.get_recordings() == before
