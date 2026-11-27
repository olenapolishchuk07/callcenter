package callcenter;

import com.google.inject.Inject;

public class CallCenterController {
    private final Call call;
    private final CallCenterWebView view;

    @Inject
    public CallCenterController(Call call, CallCenterWebView view) {
        if (call == null) {
            throw new IllegalArgumentException("Модель дзвінка є обов'язковою.");
        }
        if (view == null) {
            throw new IllegalArgumentException("Вигляд дзвінка є обов'язковим.");
        }
        this.call = call;
        this.view = view;
    }

    public CallCenterController(Call call) {
        this(call, new CallCenterWebView());
    }

    public CallCenterWebView.HttpResult readAll() {
        return view.read(call.findAllRecordings());
    }

    public CallCenterWebView.HttpResult create(String recordingId, Object duration, String createdAt) {
        try {
            CallRecording recording = new CallRecording(recordingId, duration, createdAt);
            return view.create(call.addRecording(recording));
        } catch (IllegalArgumentException exception) {
            return view.failure(CallCenterOperationResult.failure(
                    CallCenterOperationResult.Type.INVALID, exception.getMessage()));
        }
    }

    public CallCenterWebView.HttpResult update(String pathId, String recordingId, Object duration, String createdAt) {
        try {
            CallRecording recording = new CallRecording(recordingId, duration, createdAt);
            return view.update(call.updateRecording(pathId, recording));
        } catch (IllegalArgumentException exception) {
            return view.failure(CallCenterOperationResult.failure(
                    CallCenterOperationResult.Type.INVALID, exception.getMessage()));
        }
    }

    public CallCenterWebView.HttpResult delete(String recordingId) {
        return view.delete(call.deleteRecording(recordingId));
    }

    public CallCenterWebView.HttpResult invalidJson() {
        return view.invalidJson();
    }

    public CallCenterWebView.HttpResult storageError() {
        return view.storageError();
    }

}
