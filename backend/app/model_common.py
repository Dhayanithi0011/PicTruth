import os
import threading
from typing import Dict

import joblib
import numpy as np
from PIL import Image

import tensorflow as tf

tf.config.set_visible_devices([], "GPU")

from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.applications.efficientnet import preprocess_input
from tensorflow.keras.layers import GlobalAveragePooling2D
from tensorflow.keras.models import Model

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
IMG_SIZE = (224, 224)

_extractor = None
_extractor_lock = threading.Lock()
# Keras models are not guaranteed to be safe for concurrent predict() calls.
_predict_lock = threading.Lock()


def get_feature_extractor():
    """One EfficientNetB0 shared by every detector, loaded once per process."""
    global _extractor
    with _extractor_lock:
        if _extractor is None:
            base = EfficientNetB0(
                weights="imagenet",
                include_top=False,
                input_shape=(*IMG_SIZE, 3),
            )
            x = GlobalAveragePooling2D()(base.output)
            _extractor = Model(inputs=base.input, outputs=x)
            print("[INFO] Shared EfficientNetB0 feature extractor loaded.")
    return _extractor


class IdentityScaler:
    def transform(self, X):
        return np.asarray(X)


def _load_joblib(path: str, label: str):
    if not os.path.exists(path):
        print(f"[WARNING] Missing {label}: {path}")
        return None
    try:
        print(f"[INFO] Loading {label} -> {path}")
        return joblib.load(path)
    except Exception as e:
        print(f"[ERROR] Failed to load {label}: {e}")
        return None


def _preprocess(pil_image: Image.Image) -> np.ndarray:
    arr = np.asarray(pil_image.convert("RGB").resize(IMG_SIZE), dtype=np.float32)
    return preprocess_input(np.expand_dims(arr, axis=0))


class EmbeddingClassifier:
    """EfficientNet embedding -> scaler -> XGBoost probability that the image is positive."""

    name = "classifier"

    def __init__(self, xgb_file: str, scaler_file: str):
        self.extractor = get_feature_extractor()
        self.xgb = _load_joblib(os.path.join(MODELS_DIR, xgb_file), "XGBoost model")
        scaler = _load_joblib(os.path.join(MODELS_DIR, scaler_file), "scaler")
        self.scaler = scaler if scaler is not None else IdentityScaler()

    @property
    def is_ready(self) -> bool:
        return self.xgb is not None

    def predict(self, pil_image: Image.Image) -> Dict[str, float]:
        # Raise instead of returning a fake "Real" result when the model is missing.
        if not self.is_ready:
            raise RuntimeError(f"{self.name} model is not loaded")

        with _predict_lock:
            emb = self.extractor.predict(_preprocess(pil_image), verbose=0).reshape(1, -1)
            emb = self.scaler.transform(emb)
            proba_positive = float(self.xgb.predict_proba(emb)[0][1])

        return {
            "proba_ai_generated": proba_positive,
            "proba_real": 1.0 - proba_positive,
        }
