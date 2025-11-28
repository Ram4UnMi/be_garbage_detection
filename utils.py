# utils.py
import os
import time
import gdown
from ultralytics import YOLO

# Local path tempat model akan disimpan
MODEL_LOCAL = "model/best.pt"

# File ID dari Google Drive (kamu kasih ke aku)
GDRIVE_FILE_ID = "1ykKcB6XbOsdI1_1SyyPuTZpw_d5RKC02"

# Threshold default
CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", 0.25))

def download_model_from_gdrive(file_id: str, out_path: str = MODEL_LOCAL):
    """
    Download model dari Google Drive kalau belum ada.
    Menggunakan gdown (bisa bypass token konfirmasi).
    """
    if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
        print("[INFO] Model already exists locally at:", out_path)
        return

    if not file_id:
        raise RuntimeError("GDRIVE_FILE_ID not provided.")

    url = f"https://drive.google.com/uc?id={file_id}"

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    print("[INFO] Downloading YOLO model from Google Drive...")
    gdown.download(url, out_path, quiet=False)

    time.sleep(1)

    if not os.path.exists(out_path):
        raise RuntimeError("❌ Failed to download model from Google Drive")

    print("[INFO] Model successfully downloaded!")

# Try download & load model
try:
    download_model_from_gdrive(GDRIVE_FILE_ID)
    model = YOLO(MODEL_LOCAL)
    print("[INFO] YOLO model loaded successfully.")
except Exception as e:
    print(f"[ERROR] Model not loaded: {e}")
    model = None

def predict_image(image_path, conf=CONF_THRESHOLD):
    """
    Jalankan inference dan kembalikan bounding box, class, confidence.
    """
    if model is None:
        raise RuntimeError("YOLO model is not loaded.")

    results = model.predict(source=image_path, conf=conf, save=False)[0]

    detections = []
    for box in results.boxes:
        detections.append({
            "class_name": model.names[int(box.cls)],
            "confidence": float(box.conf),
            "bbox": [float(x) for x in box.xyxy[0].tolist()]  # [x1,y1,x2,y2]
        })
    return detections