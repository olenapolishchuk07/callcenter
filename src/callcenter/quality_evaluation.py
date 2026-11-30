class QualityEvaluation:
    def __init__(self, score: int, comment: str = ""):
        if not isinstance(score, int) or isinstance(score, bool):
            raise ValueError("Оцінка якості має бути цілим числом.")
        self.score = score
        self.comment = comment
