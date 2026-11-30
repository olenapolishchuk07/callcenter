from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse

from .call_center_controller import CallCenterController
from .call_center_web_view import CallCenterWebView


class FastAPIWebServer:
    def __init__(self, controller: CallCenterController, view: CallCenterWebView):
        self.controller = controller
        self.view = view
        self.static_dir = Path(__file__).resolve().parent / "static"
        self.app = FastAPI()

        @self.app.get("/")
        async def root():
            return RedirectResponse("/index.html", status_code=307)

        @self.app.get("/index.html")
        async def index():
            return FileResponse(self.static_dir / "index.html")

        @self.app.get("/script.js")
        async def script():
            return FileResponse(self.static_dir / "script.js", media_type="text/javascript")

        @self.app.get("/style.css")
        async def style():
            return FileResponse(self.static_dir / "style.css", media_type="text/css")

        @self.app.get("/api/CallCenter")
        async def read_all():
            result = self.view.read(self.controller.read_all())
            return JSONResponse(status_code=result.status, content=result.body)

        @self.app.post("/api/CallCenter")
        async def create(request: Request):
            payload = await self._read_json(request)
            if isinstance(payload, JSONResponse):
                return payload
            result = self.view.create(
                self.controller.create(
                    payload.get("recordingId"),
                    payload.get("duration"),
                    payload.get("createdAt"),
                )
            )
            return JSONResponse(status_code=result.status, content=result.body)

        @self.app.put("/api/CallCenter/{recording_id}")
        async def update(recording_id: str, request: Request):
            payload = await self._read_json(request)
            if isinstance(payload, JSONResponse):
                return payload
            result = self.view.update(
                self.controller.update(
                    recording_id,
                    payload.get("recordingId"),
                    payload.get("duration"),
                    payload.get("createdAt"),
                )
            )
            return JSONResponse(status_code=result.status, content=result.body)

        @self.app.delete("/api/CallCenter/{recording_id}")
        async def delete(recording_id: str):
            result = self.view.delete(self.controller.delete(recording_id))
            return JSONResponse(status_code=result.status, content=result.body)

    async def _read_json(self, request: Request):
        try:
            payload = await request.json()
        except Exception:
            return JSONResponse(
                status_code=400,
                content={"message": "Некоректне JSON-повідомлення."},
            )
        if not isinstance(payload, dict):
            return JSONResponse(
                status_code=400,
                content={"message": "Некоректне JSON-повідомлення."},
            )
        return payload

    def start(self) -> None:
        raise NotImplementedError("Запуск uvicorn налаштовано в композиційному корені.")
