class ConversationSummary:
    def __init__(self, text: str):
        if not text or not text.strip():
            raise ValueError("Підсумок розмови є обов'язковим.")
        self.text = text.strip()
