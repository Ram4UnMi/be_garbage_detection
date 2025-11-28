# utils.py
import os
import time
import gdown
from dotenv import load_dotenv
from ultralytics import YOLO

# load .env if exists
load_dotenv()

# ---- CONFIG (hardcoded default, but overrideable via .env) ----
HARDCODE_GDRIVE_FILE_ID = "1ykKcB6XbOsdI1_1SyyPuTZpw_d5RKC02"  # your Drive file id
GDRIVE_FILE_ID = os.getenv("GDRIVE_FILE_ID", HARDCODE_GDRIVE_FILE_ID)
MODEL_LOCAL = os.getenv("MODEL_LOCAL", "model/best.pt")
CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", 0.25))
# ---------------------------------------------------------------

def download_model_from_gdrive(file_id: str = GDRIVE_FILE_ID, out_path: str = MODEL_LOCAL):
    """
    Download model dari Google Drive jika belum ada di local.
    Menggunakan gdown yang menangani confirm token untuk file besar.
    """
    if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
        print("[utils] Model sudah ada:", out_path)
        return

    if not file_id:
        raise RuntimeError("GDRIVE_FILE_ID tidak disediakan (via .env atau hardcoded).")

    url = f"https://drive.google.com/uc?id={file_id}"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    print("[utils] Mengunduh model dari Google Drive:", url)
    gdown.download(url, out_path, quiet=False)
    time.sleep(1)

    if not os.path.exists(out_path) or os.path.getsize(out_path) < 1000:
        raise RuntimeError("Gagal mengunduh model dari Google Drive. Periksa file ID & permission (Anyone with link).")

    print("[utils] Model berhasil diunduh ke:", out_path)


# Try download & load model at import time (cold-start)
model = None
try:
    download_model_from_gdrive(GDRIVE_FILE_ID)
    model = YOLO(MODEL_LOCAL)
    print("[utils] YOLO model berhasil dimuat.")
except Exception as e:
    print(f"[utils] Peringatan: model tidak termuat pada startup: {e}")
    model = None


def predict_image(image_path: str, conf: float = CONF_THRESHOLD):
    """
    Jalankan inference pada image path.
    Kembalikan list deteksi: {class_name, confidence, bbox: [x1,y1,x2,y2]}
    """
    if model is None:
        raise RuntimeError("Model YOLO belum dimuat.")
    results = model.predict(source=image_path, conf=conf, save=False)[0]

    dets = []
    for box in results.boxes:
        # book-keeping: ensure types converted to python native types
        cls_idx = int(box.cls) if hasattr(box, "cls") else int(box.cls)
        conf_v = float(box.conf) if hasattr(box, "conf") else float(box.conf)
        xyxy = box.xyxy[0].tolist() if hasattr(box, "xyxy") else box.xyxy.tolist()
        # get class name (model.names available)
        try:
            cname = model.names[cls_idx]
        except Exception:
            cname = str(cls_idx)
        dets.append({
            "class_name": str(cname),
            "confidence": float(conf_v),
            "bbox": [float(x) for x in xyxy]
        })
    return dets