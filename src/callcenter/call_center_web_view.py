from .call_center_operation_result import CallCenterOperationResult, OperationType


class CallCenterWebView:
    class HttpResult:
        def __init__(self, status: int, body: object):
            self.status = status
            self.body = body

    def read(self, result: CallCenterOperationResult) -> HttpResult:
        if not result.success:
            return self.failure(result)
        body = [
            {
                "recordingId": item.recording_id,
                "duration": item.duration,
                "createdAt": item.created_at.isoformat(),
            }
            for item in (result.recordings or [])
        ]
        return self.HttpResult(200, body)

    def create(self, result: CallCenterOperationResult) -> HttpResult:
        return self.HttpResult(201, {"message": result.message}) if result.success else self.failure(result)

    def update(self, result: CallCenterOperationResult) -> HttpResult:
        return self.HttpResult(200, {"message": result.message}) if result.success else self.failure(result)

    def delete(self, result: CallCenterOperationResult) -> HttpResult:
        return self.HttpResult(200, {"message": result.message}) if result.success else self.failure(result)

    def failure(self, result: CallCenterOperationResult) -> HttpResult:
        status = {
            OperationType.INVALID: 400,
            OperationType.NOT_FOUND: 404,
            OperationType.CONFLICT: 409,
            OperationType.STORAGE_ERROR: 500,
        }.get(result.type, 400)
        return self.HttpResult(status, {"message": result.message})
