from enum import Enum
from typing import Any

from .call_recording import CallRecording


class OperationType(str, Enum):
    SUCCESS = "SUCCESS"
    INVALID = "INVALID"
    CONFLICT = "CONFLICT"
    NOT_FOUND = "NOT_FOUND"
    STORAGE_ERROR = "STORAGE_ERROR"


class CallCenterOperationResult:
    def __init__(
        self,
        success: bool,
        message: str,
        type: OperationType,
        recordings: list[CallRecording] | None = None,
        recording: CallRecording | None = None,
    ):
        self.success = success
        self.message = message
        self.type = type
        self.recordings = recordings
        self.recording = recording

    @classmethod
    def success(
        cls,
        message: str,
        recording: CallRecording | None = None,
        recordings: list[CallRecording] | None = None,
    ) -> "CallCenterOperationResult":
        return cls(True, message, OperationType.SUCCESS, recordings, recording)

    @classmethod
    def failure(cls, type: OperationType, message: str) -> "CallCenterOperationResult":
        return cls(False, message, type)
