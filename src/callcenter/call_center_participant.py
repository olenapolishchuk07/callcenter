class CallCenterParticipant:
    def __init__(self, name: str):
        if not name or not name.strip():
            raise ValueError("Ім'я учасника є обов'язковим.")
        self.name = name.strip()
