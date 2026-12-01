from datetime import datetime

import pytest

from callcenter.call_recording import CallRecording


@pytest.mark.parametrize("recording_id", [None, "", "   ", "\t"])
def test_recording_id_is_required(recording_id):
    with pytest.raises(ValueError, match="Ідентифікатор запису є обов'язковим"):
        CallRecording(recording_id, 10, "2026-11-29T12:00:00")


@pytest.mark.parametrize(
    ("duration", "message"),
    [
        (-1, "Тривалість запису не може бути від'ємною"),
        (True, "Тривалість запису має бути невід'ємною"),
        (False, "Тривалість запису має бути невід'ємною"),
        (1.5, "Тривалість запису має бути невід'ємною"),
        ("abc", "Тривалість запису має бути невід'ємною"),
        (2**31, "Тривалість запису має бути невід'ємною"),
        (float("nan"), "Тривалість запису має бути невід'ємною"),
        (float("inf"), "Тривалість запису має бути невід'ємною"),
    ],
)
def test_duration_validation(duration, message):
    with pytest.raises(ValueError, match=message):
        CallRecording("R1", duration, "2026-11-29T12:00:00")


@pytest.mark.parametrize("created_at", [None, "", "   "])
def test_created_at_is_required(created_at):
    with pytest.raises(ValueError, match="Дата й час створення є обов'язковими"):
        CallRecording("R1", 10, created_at)


def test_created_at_must_be_iso8601():
    with pytest.raises(ValueError, match="коректним ISO-8601"):
        CallRecording("R1", 10, "not-a-date")


def test_valid_recording():
    recording = CallRecording("R1", 10, "2026-11-29T12:00:00")
    assert recording.recording_id == "R1"
    assert recording.duration == 10
    assert isinstance(recording.created_at, datetime)
