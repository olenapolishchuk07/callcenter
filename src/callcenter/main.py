from pathlib import Path

import uvicorn

from .call import Call
from .call_center_controller import CallCenterController
from .call_center_web_view import CallCenterWebView
from .client import Client
from .fastapi_web_server import FastAPIWebServer
from .operator import Operator
from .sqlite_recording_store import SqliteRecordingStore
from .telephony_service import TelephonyService


def create_app(db_path: str | Path | None = None):
    if db_path is None:
        db_path = Path(__file__).resolve().parents[2] / "data" / "callcenter.db"
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    store = SqliteRecordingStore(db_path)
    call = Call(
        "callcenter",
        Client("Клієнт"),
        Operator("Оператор", available=True),
        TelephonyService(available=True),
        store,
    )
    controller = CallCenterController(call)
    view = CallCenterWebView()
    return FastAPIWebServer(controller, view).app


def run() -> None:
    uvicorn.run(create_app(), host="127.0.0.1", port=8080)
