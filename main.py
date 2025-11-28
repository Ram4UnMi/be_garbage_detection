# main.py
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import uuid, os

from utils import predict_image
import schedule_utils as su

app = FastAPI(title="YOLOv8 Garbage Detection - Schedules")

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
def root():
    return {"message": "YOLOv8 Garbage Detection API - running"}

@app.get("/regions")
def regions():
    regs = su.get_all_regions()
    return {"regions": regs}

@app.get("/schedules")
def schedules(region: str = ""):
    if not region:
        return JSONResponse({"error": "Parameter region required"}, status_code=400)
    rows = su.get_schedules_for_region(region)
    return {"region": region, "schedules": rows}

@app.post("/predict")
async def predict(file: UploadFile = File(...), region: str = Form(...)):
    # simpan file sementara
    file_id = f"{uuid.uuid4()}.jpg"
    file_path = os.path.join(UPLOAD_DIR, file_id)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    try:
        detections = predict_image(file_path)
    except Exception as e:
        return JSONResponse({"error": f"Inference error: {e}"}, status_code=500)

    results = []
    for det in detections:
        label = det.get("class_name")
        conf = det.get("confidence")
        cat = su.get_category_from_label(label)
        if not cat:
            results.append({
                "label": label,
                "confidence": conf,
                "category": None,
                "region": region,
                "message": "Data tersebut belum terdaftar dalam sistem"
            })
            continue

        schedule = su.get_schedule_for(region, cat)
        if not schedule:
            results.append({
                "label": label,
                "confidence": conf,
                "category": cat,
                "region": region,
                "message": "Data tersebut belum terdaftar dalam sistem"
            })
        else:
            results.append({
                "label": label,
                "confidence": conf,
                "category": cat,
                "region": region,
                "pickup_day": schedule.get("pickup_day"),
                "pickup_week_pattern": schedule.get("pickup_week_pattern"),
                "notes": schedule.get("notes",""),
                "message": "OK"
            })

    return JSONResponse({
        "file": file_id,
        "detections": results
    })