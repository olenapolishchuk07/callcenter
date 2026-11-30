import pytest

from callcenter.call import Call
from callcenter.call_center_controller import CallCenterController
from callcenter.call_center_web_view import CallCenterWebView
from callcenter.client import Client
from callcenter.fastapi_web_server import FastAPIWebServer
from callcenter.operator import Operator
from callcenter.sqlite_recording_store import SqliteRecordingStore
from callcenter.telephony_service import TelephonyService


@pytest.fixture
def tmp_store(tmp_path):
    store = SqliteRecordingStore(tmp_path / "callcenter.db")
    yield store
    store.close()


@pytest.fixture
def client(tmp_store):
    call = Call(
        "callcenter",
        Client("Клієнт"),
        Operator("Оператор", available=True),
        TelephonyService(available=True),
        tmp_store,
    )
    server = FastAPIWebServer(
        CallCenterController(call),
        CallCenterWebView(),
    )
    from fastapi.testclient import TestClient

    with TestClient(server.app) as test_client:
        yield test_client
