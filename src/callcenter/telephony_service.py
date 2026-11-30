class TelephonyService:
    def __init__(self, available: bool = True):
        self.available = available

    def start_call(self, call_id: str) -> bool:
        return self.available

    def end_call(self, call_id: str) -> bool:
        return self.available
