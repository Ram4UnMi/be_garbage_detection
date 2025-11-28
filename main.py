# main.py
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import uuid
import os

from utils import predict_image

app = FastAPI(title="YOLOv8 API - Garbage Detection")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
def root():
    return {"message": "YOLOv8 Garbage Detection API is running."}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # Simpan file sementara
    file_id = f"{uuid.uuid4()}.jpg"
    file_path = os.path.join(UPLOAD_DIR, file_id)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Jalankan inference
    detections = predict_image(file_path)

    return JSONResponse({
        "file": file_id,
        "detections": detections
    })