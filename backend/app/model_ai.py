from app.model_common import EmbeddingClassifier


class PicTruthAIDetector(EmbeddingClassifier):
    name = "ai_detector"

    def __init__(self):
        super().__init__(xgb_file="xgb_ai_generated.joblib", scaler_file="scaler_ai.pkl")
