# utils.py (minimal)
import os
from ultralytics import YOLO
from google.cloud import storage

MODEL_LOCAL = "/model/best.pt"
MODEL_GCS_URI = os.getenv("MODEL_GCS_URI")  # e.g. gs://my-bucket/best.pt

def download_model_from_gcs():
    if os.path.exists(MODEL_LOCAL):
        return
    if not MODEL_GCS_URI:
        raise RuntimeError("MODEL_GCS_URI not set")
    client = storage.Client()
    bucket_name, blob_path = MODEL_GCS_URI.replace("gs://", "").split("/", 1)
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_path)
    os.makedirs(os.path.dirname(MODEL_LOCAL), exist_ok=True)
    blob.download_to_filename(MODEL_LOCAL)
    print("Model downloaded to", MODEL_LOCAL)

# load model once
try:
    download_model_from_gcs()
    model = YOLO(MODEL_LOCAL)
except Exception as e:
    print("Model load failed:", e)
    model = None

def predict_image(image_path, conf=0.25):
    if model is None:
        raise RuntimeError("Model not loaded")
    res = model.predict(source=image_path, conf=conf, save=False)[0]
    detections = []
    for box in res.boxes:
        detections.append({
            "class_name": model.names[int(box.cls)],
            "confidence": float(box.conf),
            "bbox": [float(x) for x in box.xyxy[0].tolist()]
        })
    return detections