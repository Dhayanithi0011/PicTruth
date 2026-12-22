import os
from tensorflow.keras.applications import EfficientNetB0

MODELS_DIR = r"C:\Users\Admin\Desktop\pictruth-ch\backend\models"
weights_path = os.path.join(MODELS_DIR, "efnet_edited_weights.h5")  

model = EfficientNetB0(weights=None, include_top=False, pooling="avg", input_shape=(224,224,3))

model.load_weights(weights_path)
print(f"[SAVED] EfficientNet edited weights loaded successfully → {weights_path}")

