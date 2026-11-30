from __future__ import annotations

from .call_recording import CallRecording
from .call_center_operation_result import CallCenterOperationResult, OperationType
from .client import Client
from .operator import Operator
from .telephony_service import TelephonyService
from .quality_evaluation import QualityEvaluation
from .conversation_summary import ConversationSummary
from .recording_store import RecordingStore


class Call:
    def __init__(
        self,
        call_id: str,
        client: Client,
        operator: Operator,
        telephony_service: TelephonyService,
        recording_store: RecordingStore | None = None,
    ):
        if not call_id or not call_id.strip() or client is None or operator is None or telephony_service is None:
            raise ValueError("Для дзвінка потрібні ідентифікатор, учасники та служба телефонії.")
        self.call_id = call_id.strip()
        self.client = client
        self.operator = operator
        self.telephony_service = telephony_service
        self.recording_store = recording_store
        self.state = "NewRequest"
        self.recording: CallRecording | None = None
        self.recordings: list[CallRecording] = []
        self.quality_evaluation: QualityEvaluation | None = None
        self.summary: ConversationSummary | None = None

    def start(self) -> bool:
        if self.state != "NewRequest":
            raise RuntimeError("Дзвінок можна розпочати лише для нової заявки.")
        if not self.operator.is_available():
            self.state = "OperatorUnavailable"
            return False
        if not self.telephony_service.start_call(self.call_id):
            self.state = "CallFailed"
            return False
        self.state = "CallInProgress"
        return True

    def reject_request(self) -> None:
        if self.state != "NewRequest":
            raise RuntimeError("Відхилити можна лише нову заявку.")
        self.state = "RequestRejected"

    def get_recordings(self) -> list[CallRecording]:
        if self.recording_store is None:
            return list(self.recordings)
        stored = self.recording_store.find_all()
        self.recordings = list(stored)
        return list(self.recordings)

    def find_all_recordings(self) -> CallCenterOperationResult:
        try:
            return CallCenterOperationResult.success("Записи прочитано.", recordings=self.get_recordings())
        except RuntimeError:
            return CallCenterOperationResult.failure(
                OperationType.STORAGE_ERROR, "Не вдалося прочитати записи зі сховища."
            )

    def changes_forbidden(self) -> bool:
        if not self.operator.is_available():
            return True
        return self.state in {"RequestRejected", "CallFailed", "QualityEvaluated", "SummarySent"}

    def add_recording(self, recording: CallRecording) -> CallCenterOperationResult:
        if recording is None:
            return CallCenterOperationResult.failure(OperationType.INVALID, "Дані запису є некоректними.")
        if self.changes_forbidden():
            return CallCenterOperationResult.failure(
                OperationType.CONFLICT, "Зміну записів заборонено поточним станом дзвінка."
            )
        try:
            if self.recording_store is not None and self.recording_store.find_by_id(recording.recording_id) is not None:
                return CallCenterOperationResult.failure(
                    OperationType.CONFLICT, "Запис із таким recordingId вже існує."
                )
            if self.recording_store is not None:
                self.recording_store.insert(recording)
            self.recordings.append(recording)
            self.get_recordings()
            return CallCenterOperationResult.success("Запис успішно додано.", recording=recording)
        except ValueError as exc:
            message = str(exc)
            if "вже існує" in message:
                return CallCenterOperationResult.failure(OperationType.CONFLICT, message)
            return CallCenterOperationResult.failure(OperationType.INVALID, message)
        except RuntimeError:
            return CallCenterOperationResult.failure(
                OperationType.STORAGE_ERROR, "Не вдалося зберегти запис через помилку сховища."
            )

    def add_recording_values(self, recording_id: str, duration: object, created_at: str) -> CallCenterOperationResult:
        try:
            return self.add_recording(CallRecording(recording_id, duration, created_at))
        except ValueError as exc:
            return CallCenterOperationResult.failure(OperationType.INVALID, str(exc))

    def update_recording(self, recording_id: str, recording: CallRecording) -> CallCenterOperationResult:
        try:
            if recording_id is None or (
                self.recording_store is not None and self.recording_store.find_by_id(recording_id) is None
            ):
                return CallCenterOperationResult.failure(OperationType.NOT_FOUND, "Запис не знайдено.")
            if recording is None or recording_id.strip() != recording.recording_id:
                return CallCenterOperationResult.failure(
                    OperationType.INVALID, "Ідентифікатор запису в тілі й адресі має збігатися."
                )
            if self.changes_forbidden():
                return CallCenterOperationResult.failure(
                    OperationType.CONFLICT, "Зміну записів заборонено поточним станом дзвінка."
                )
            if self.recording_store is not None:
                self.recording_store.update(recording)
            self.get_recordings()
            return CallCenterOperationResult.success("Запис успішно виправлено.", recording=recording)
        except ValueError as exc:
            return CallCenterOperationResult.failure(OperationType.INVALID, str(exc))
        except RuntimeError:
            return CallCenterOperationResult.failure(
                OperationType.STORAGE_ERROR, "Не вдалося оновити запис через помилку сховища."
            )

    def delete_recording(self, recording_id: str) -> CallCenterOperationResult:
        if recording_id is None or not recording_id.strip():
            return CallCenterOperationResult.failure(OperationType.INVALID, "Ідентифікатор запису є обов'язковим.")
        try:
            if self.recording_store is not None and self.recording_store.find_by_id(recording_id) is None:
                return CallCenterOperationResult.failure(OperationType.NOT_FOUND, "Запис не знайдено.")
            if self.changes_forbidden():
                return CallCenterOperationResult.failure(
                    OperationType.CONFLICT, "Зміну записів заборонено поточним станом дзвінка."
                )
            if self.recording_store is not None and not self.recording_store.delete(recording_id):
                return CallCenterOperationResult.failure(OperationType.NOT_FOUND, "Запис не знайдено.")
            self.recordings = [item for item in self.recordings if item.recording_id != recording_id]
            self.get_recordings()
            return CallCenterOperationResult.success("Запис успішно видалено.")
        except RuntimeError:
            return CallCenterOperationResult.failure(
                OperationType.STORAGE_ERROR, "Не вдалося видалити запис через помилку сховища."
            )
