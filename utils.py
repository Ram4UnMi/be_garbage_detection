# utils.py
import os
import time
import gdown
from ultralytics import YOLO
from dotenv import load_dotenv

# Load .env if exists (this is optional - .env is separate)
load_dotenv()

# ---- CONFIG ----
# Hardcoded fallback file id (your Drive model file)
HARDCODE_GDRIVE_FILE_ID = "1ykKcB6XbOsdI1_1SyyPuTZpw_d5RKC02"

# If .env provides GDRIVE_FILE_ID, it will override the hardcoded value
GDRIVE_FILE_ID = os.getenv("GDRIVE_FILE_ID", HARDCODE_GDRIVE_FILE_ID)

# Model local path
MODEL_LOCAL = "model/best.pt"

# Confidence threshold (can override with .env)
CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", os.getenv("CONF_THRESHOLD", 0.25)))

# -----------------

def download_model_from_gdrive(file_id: str = GDRIVE_FILE_ID, out_path: str = MODEL_LOCAL):
    """
    Download model dari Google Drive jika belum ada di local.
    Menggunakan gdown sehingga bisa menangani file besar.
    """
    if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
        print("[INFO] Model sudah tersedia di local:", out_path)
        return

    if not file_id:
        raise RuntimeError("GDRIVE_FILE_ID tidak disediakan (via .env atau hardcoded).")

    url = f"https://drive.google.com/uc?id={file_id}"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    print("[INFO] Mengunduh model YOLO dari Google Drive...")
    gdown.download(url, out_path, quiet=False)

    # kecil jeda supaya file flush
    time.sleep(1)

    if not os.path.exists(out_path) or os.path.getsize(out_path) < 1000:
        raise RuntimeError("Gagal mengunduh model dari Google Drive. Cek file ID & permission (Anyone with link).")

    print("[INFO] Model berhasil diunduh ke:", out_path)


# Load model at startup (try)
try:
    download_model_from_gdrive(GDRIVE_FILE_ID)
    model = YOLO(MODEL_LOCAL)
    print("[INFO] YOLO model berhasil dimuat.")
except Exception as e:
    print(f"[ERROR] Model tidak berhasil dimuat: {e}")
    model = None


def predict_image(image_path, conf=CONF_THRESHOLD):
    """
    Jalankan inference dan kembalikan list deteksi.
    Output: [{class_name, confidence, bbox:[x1,y1,x2,y2]}, ...]
    """
    if model is None:
        raise RuntimeError("Model YOLO belum dimuat.")

    results = model.predict(source=image_path, conf=conf, save=False)[0]

    detections = []
    for box in results.boxes:
        detections.append({
            "class_name": model.names[int(box.cls)],
            "confidence": float(box.conf),
            "bbox": [float(x) for x in box.xyxy[0].tolist()]
        })
    return detections