# main.py
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import uuid, os
from utils import predict_image, download_model_from_gcs

app = FastAPI()

# ensure model (download at cold-start)
download_model_from_gcs()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    file_id = f"{uuid.uuid4()}.jpg"
    path = os.path.join(UPLOAD_FOLDER, file_id)
    with open(path, "wb") as f:
        f.write(await file.read())

    detections = predict_image(path, conf=0.25)
    return JSONResponse({"file": file_id, "detections": detections})

@app.get("/health")
def health():
    return {"status":"ok"}