from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import uuid, os

# Import koneksi database kita
from database import SessionLocal, engine
from models import Base, Schedule # Import model tabel

from utils import predict_image
import schedule_utils as su # Kita tetap pakai ini untuk mapping label (Banana -> Burnable)

# Buat tabel jika belum ada (opsional jika sudah pakai seed.py, tapi aman ditaruh sini)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="YOLOv8 Garbage Detection - Schedules")

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- DEPENDENCY ---
# Fungsi ini memastikan database dibuka dan ditutup dengan benar tiap request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "YOLOv8 Garbage Detection API - running with SQLite"}

@app.get("/regions")
def regions(db: Session = Depends(get_db)):
    # Mengambil daftar subregion unik dari database
    # Contoh hasil: ["Shinjuku", "Kita", "Sapporo (Chuo-ku)"]
    regions_query = db.query(Schedule.subregion).distinct().all()
    # regions_query isinya list of tuples [('Shinjuku',), ('Kita',)...]
    # Kita ratakan jadi list string biasa
    regs = [r[0] for r in regions_query]
    return {"regions": regs}

@app.get("/schedules")
def schedules(region: str = "", db: Session = Depends(get_db)):
    if not region:
        return JSONResponse({"error": "Parameter region required"}, status_code=400)
    
    # Query ke DB: Cari jadwal berdasarkan subregion (contoh: 'Shinjuku')
    # Kita cari berdasarkan 'subregion' karena itu yang unik per kota
    rows = db.query(Schedule).filter(Schedule.subregion == region).all()
    
    if not rows:
         return JSONResponse({"error": "Region not found"}, status_code=404)

    return {"region": region, "schedules": rows}

@app.post("/predict")
async def predict(
    file: UploadFile = File(...), 
    region: str = Form(...),
    db: Session = Depends(get_db) # Inject database di sini
):
    # 1. Simpan file sementara
    file_id = f"{uuid.uuid4()}.jpg"
    file_path = os.path.join(UPLOAD_DIR, file_id)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # 2. Prediksi Gambar (YOLO)
    try:
        detections = predict_image(file_path)
    except Exception as e:
        return JSONResponse({"error": f"Inference error: {e}"}, status_code=500)

    results = []
    for det in detections:
        label = det.get("class_name") # Misal: "Banana"
        conf = det.get("confidence")
        
        # 3. Ambil Kategori dari Label (Mapping YAML)
        # Bagian ini tetap pakai schedule_utils karena datanya ada di labels.yaml
        # Logic: Banana -> Burnable
        cat = su.get_category_from_label(label) 
        
        # Mapping nama kategori dari YAML (English) ke Database (Indo) jika perlu
        # Asumsi di database kita simpan: 'Bakar', 'Plastik', 'Daur Ulang'
        # Tapi labels.yaml outputnya: 'Burnable', 'Plastic', etc.
        # Kita perlu kamus penerjemah kecil di sini atau di su.
        category_map = {
            "Burnable": "Bakar",
            "Recyclable": "Daur Ulang",
            "Plastic": "Plastik",
            "Non-burnable": "Non-bakar"
        }
        db_category = category_map.get(cat, cat) # Default pakai nama asli jika tidak ada di map

        if not cat:
            results.append({
                "label": label, "confidence": conf, "category": None,
                "region": region, "message": "Kategori tidak ditemukan untuk label ini"
            })
            continue

        # 4. Query Jadwal ke Database
        # Cari jadwal dimana subregion=... DAN waste_category=...
        schedule_item = db.query(Schedule).filter(
            Schedule.subregion == region,
            Schedule.waste_category == db_category
        ).first()

        if not schedule_item:
            results.append({
                "label": label, "confidence": conf, "category": cat,
                "region": region, "message": f"Jadwal tidak ditemukan untuk kategori {db_category} di {region}"
            })
        else:
            results.append({
                "label": label,
                "confidence": conf,
                "category": cat,
                "waste_category_db": db_category,
                "region": region,
                # Ambil data dari object database
                "pickup_day": schedule_item.pickup_day,
                "pickup_week_pattern": schedule_item.pickup_week_pattern,
                "notes": schedule_item.notes,
                "message": "OK"
            })

    return JSONResponse({
        "file": file_id,
        "detections": results
    })