class EmailService:
    def __init__(self, available: bool = True):
        self.available = available

    def send(self, address: str, subject: str, body: str) -> bool:
        return self.available
