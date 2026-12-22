import os
import cv2
import numpy as np
import joblib
import tempfile
import time
from glob import glob
from tqdm import tqdm

from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.applications.efficientnet import preprocess_input
from tensorflow.keras.layers import GlobalAveragePooling2D
from tensorflow.keras.models import Model


# =====================
# PATHS
# =====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "..", "dataset")
REAL_DIR = os.path.join(DATASET_DIR, "real")
FAKE_DIR = os.path.join(DATASET_DIR, "ai")

MODEL_OUT = os.path.join(BASE_DIR, "..", "models")
os.makedirs(MODEL_OUT, exist_ok=True)

IMG_SIZE = (224, 224)
BATCH_SIZE = 32


# =====================
# GPU CHECK
# =====================
print("[INFO] Detecting GPU...")
gpus = tf.config.list_physical_devices("GPU")
if gpus:
    for gpu in gpus:
        tf.config.experimental.set_memory_growth(gpu, True)
    print(f"[INFO] GPU detected: {len(gpus)}")
else:
    print("[INFO] No GPU found, using CPU")


# =====================
# LOAD EFFICIENTNET
# =====================
print("[INFO] Loading EfficientNetB0...")
base_model = EfficientNetB0(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3),
)
x = GlobalAveragePooling2D()(base_model.output)
feature_model = Model(base_model.input, x)
print("[INFO] EfficientNetB0 ready!")


# =====================
# FEATURE EXTRACTION (SAFE)
# =====================
def extract_features_from_folder(folder, label):
    files = glob(os.path.join(folder, "*"))
    features, labels = [], []

    for i in tqdm(range(0, len(files), BATCH_SIZE),
                  desc=f"Extracting {os.path.basename(folder)}",
                  unit="batch"):
        batch_files = files[i:i + BATCH_SIZE]
        batch_imgs = []

        for f in batch_files:
            img = cv2.imread(f)
            if img is None:
                continue
            img = cv2.resize(img, IMG_SIZE)
            batch_imgs.append(img)

        if not batch_imgs:
            continue

        batch_imgs = np.array(batch_imgs, dtype=np.float32)
        batch_imgs = preprocess_input(batch_imgs)

        batch_features = feature_model.predict(batch_imgs, verbose=0)
        features.append(batch_features)
        labels.extend([label] * len(batch_features))

    return np.vstack(features), np.array(labels)


print("[INFO] Extracting features for REAL images...")
real_features, real_labels = extract_features_from_folder(REAL_DIR, 0)

print("[INFO] Extracting features for AI images...")
fake_features, fake_labels = extract_features_from_folder(FAKE_DIR, 1)

X = np.vstack([real_features, fake_features])
y = np.hstack([real_labels, fake_labels])

print("[INFO] Feature matrix shape:", X.shape)


# =====================
# SCALING
# =====================
print("[INFO] Scaling features...")
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)


# =====================
# TRAIN XGBOOST
# =====================
print("[INFO] Training XGBoost...")
xgb = XGBClassifier(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=6,
    subsample=0.9,
    colsample_bytree=0.9,
    eval_metric="logloss",
    use_label_encoder=False
)

xgb.fit(X_scaled, y)
print("[INFO] XGBoost training complete!")


# =====================
# SAVE MODELS
# =====================
joblib.dump(xgb, os.path.join(MODEL_OUT, "xgb_ai_generated.joblib"))
joblib.dump(scaler, os.path.join(MODEL_OUT, "scaler_ai.pkl"))

print("\n==============================")
print("AI DETECTION TRAINING COMPLETED SUCCESSFULLY!")
print("==============================")

