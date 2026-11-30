from typing import Protocol


class ConversationScript(Protocol):
    def opening(self) -> str: ...

    def closing(self) -> str: ...
