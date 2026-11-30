from .call import Call
from .call_recording import CallRecording
from .call_center_operation_result import CallCenterOperationResult, OperationType


class CallCenterController:
    def __init__(self, call: Call):
        if call is None:
            raise ValueError("Модель дзвінка є обов'язковою.")
        self.call = call

    def read_all(self) -> CallCenterOperationResult:
        return self.call.find_all_recordings()

    def create(self, recording_id: str, duration: object, created_at: str) -> CallCenterOperationResult:
        try:
            recording = CallRecording(recording_id, duration, created_at)
            return self.call.add_recording(recording)
        except ValueError as exc:
            return CallCenterOperationResult.failure(OperationType.INVALID, str(exc))

    def update(self, path_id: str, recording_id: str, duration: object, created_at: str) -> CallCenterOperationResult:
        try:
            recording = CallRecording(recording_id, duration, created_at)
            return self.call.update_recording(path_id, recording)
        except ValueError as exc:
            return CallCenterOperationResult.failure(OperationType.INVALID, str(exc))

    def delete(self, recording_id: str) -> CallCenterOperationResult:
        return self.call.delete_recording(recording_id)
