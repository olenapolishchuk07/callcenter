from .call_center_participant import CallCenterParticipant


class Operator(CallCenterParticipant):
    def __init__(self, name: str, available: bool = True):
        super().__init__(name)
        self.available = available

    def is_available(self) -> bool:
        return self.available
