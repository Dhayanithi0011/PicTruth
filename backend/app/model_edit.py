from app.model_common import EmbeddingClassifier


class PicTruthEditDetector(EmbeddingClassifier):
    name = "edit_detector"

    def __init__(self):
        super().__init__(xgb_file="xgb_edited.joblib", scaler_file="scaler_edited.pkl")
