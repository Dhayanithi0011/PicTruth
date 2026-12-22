"""Development-only stand-in models for wiring and smoke tests.

Writes to models_dummy/, never to models/, so it cannot overwrite the real
classifiers. The stand-ins expect 1280-dimensional EfficientNetB0 embeddings
(the size the backend produces) but are NOT accurate. Do not point the
backend at them in production.
"""
import os

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models_dummy")
N_FEATURES = 1280  # EfficientNetB0 global-average-pooled output size
N_SAMPLES = 50

os.makedirs(OUT_DIR, exist_ok=True)
rng = np.random.default_rng(0)
X = rng.random((N_SAMPLES, N_FEATURES))

# Same filenames the app loads, so only the folder differs.
for fname in ["xgb_ai_generated.joblib", "xgb_edited.joblib"]:
    y = rng.integers(0, 2, N_SAMPLES)
    clf = RandomForestClassifier(n_estimators=10, random_state=0).fit(X, y)
    joblib.dump(clf, os.path.join(OUT_DIR, fname))
    print("wrote", os.path.join(OUT_DIR, fname))

print("Dummy models written to models_dummy/. The app does not read this folder by default.")
