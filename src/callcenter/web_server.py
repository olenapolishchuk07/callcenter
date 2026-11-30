from typing import Protocol


class WebServer(Protocol):
    def start(self) -> None: ...
