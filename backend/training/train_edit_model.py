import os
import cv2
import numpy as np
from glob import glob
import joblib

import tempfile


from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.applications.efficientnet import preprocess_input
from tensorflow.keras.layers import GlobalAveragePooling2D
from tensorflow.keras.models import Model

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_DIR = os.path.join(BASE_DIR, "..", "dataset")
ORIGINAL_DIR = os.path.join(DATASET_DIR, "original")
EDITED_DIR = os.path.join(DATASET_DIR, "edited")

MODEL_OUT = os.path.join(BASE_DIR, "..", "models")
os.makedirs(MODEL_OUT, exist_ok=True)


def load_images_from_folder(folder, label):
    """Loads and resizes images from a folder, assigning a label."""
    data = []
    labels = []

    files = glob(os.path.join(folder, "*")) 
    print(f"[INFO] Loading {len(files)} images from {folder}")

    for f in files:
        try:

            img = cv2.imread(f)

            if img is None:
                print(f"[WARNING] Image is empty/invalid: {f}")
                continue
                
            img = cv2.resize(img, (224, 224))
            data.append(img)
            labels.append(label)
        except Exception as e:
            print(f"[WARNING] Could not load {f}: {e}")

    return np.array(data), np.array(labels)

orig_x, orig_y = load_images_from_folder(ORIGINAL_DIR, 0)
edit_x, edit_y = load_images_from_folder(EDITED_DIR, 1)

if len(orig_x) == 0 and len(edit_x) == 0:
    print("[ERROR] No images found. Check your 'dataset/original' and 'dataset/edited' folders.")

    exit() 

X = np.vstack((orig_x, edit_x))
y = np.hstack((orig_y, edit_y))

print("[INFO] Dataset loaded successfully!")
print("Total Images:", len(X))

print("[INFO] Loading EfficientNetB0 (pretrained)...")

try:
    gpus = tf.config.experimental.list_physical_devices('GPU')
    if gpus:
        for gpu in gpus:
            tf.config.experimental.set_memory_growth(gpu, True)
except:
    pass 

base_model = EfficientNetB0(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)

x = base_model.output
x = GlobalAveragePooling2D()(x)
feature_model = Model(inputs=base_model.input, outputs=x)

print("[INFO] EfficientNetB0 loaded successfully!")

print("[INFO] Extracting deep features...")

X_processed = preprocess_input(X.astype(np.float32))
features = feature_model.predict(X_processed, batch_size=32, verbose=1)

print("[INFO] Feature shape:", features.shape)


print("[INFO] Scaling features...")
scaler = StandardScaler()
features_scaled = scaler.fit_transform(features)

print("[INFO] Training XGBoost model...")

xgb = XGBClassifier(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=6,
    subsample=0.9,
    colsample_bytree=0.9,
    use_label_encoder=False, 
    eval_metric="logloss"
)

xgb.fit(features_scaled, y)

print("[INFO] XGBoost training complete.")

def atomic_joblib_dump(obj, final_path):
    """
    Saves an object using joblib to a temporary file, then atomically 
    replaces the final_path, ensuring data integrity.
    """
    dirpath = os.path.dirname(final_path)
    os.makedirs(dirpath, exist_ok=True)

    fd, tmp_path = tempfile.mkstemp(dir=dirpath, suffix=".tmp")
    os.close(fd) 

    try:
    
        joblib.dump(obj, tmp_path) 
        os.replace(tmp_path, final_path)

        try:
            dir_fd = os.open(dirpath, os.O_RDONLY)
            os.fsync(dir_fd)
            os.close(dir_fd)
        except PermissionError:
      
            pass
            
    except Exception as e:
  
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except:
                pass
        print(f"[ERROR] Failed to save file at {final_path}. Cleaned up temp file.")
        raise 

model_path = os.path.join(MODEL_OUT, "xgb_edited.joblib")
scaler_path = os.path.join(MODEL_OUT, "scaler_edited.pkl")

print("[INFO] Saving XGBoost model...")
atomic_joblib_dump(xgb, model_path)

print("[INFO] Saving Scaler...")
atomic_joblib_dump(scaler, scaler_path)

def verify_file(path):
    """Verifies existence and non-zero size of a saved file."""
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"[INFO] File saved: {path} ({size} bytes)")
        if size == 0:
            print("[ERROR] WARNING: file is EMPTY! Atomic save might have failed.")

            try:
                joblib.load(path)
                print("[INFO] File loaded successfully despite size 0 warning (likely OS reporting delay).")
            except Exception as e:
                print(f"[ERROR] File failed to load: {e}")
    else:
        print("[ERROR] File missing:", path)

verify_file(model_path)
verify_file(scaler_path)

print("\n==============================")
print("EDIT DETECTION TRAINING COMPLETED SUCCESSFULLY!")
print("==============================")