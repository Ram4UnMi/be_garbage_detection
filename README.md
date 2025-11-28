# Garbage Detection Backend (YOLOv8)

Backend FastAPI untuk deteksi sampah menggunakan YOLOv8 + model tersimpan di Google Drive.

## 🚀 Fitur
- Endpoint `/predict` untuk upload gambar dan mendeteksi objek.
- Model YOLO otomatis di-download dari Google Drive (pakai gdown).
- Siap deploy ke Render / Railway / Fly.io.

## 📁 Struktur Project
backend/
├─ main.py
├─ utils.py
├─ requirements.txt
├─ Dockerfile
├─ .gitignore
└─ README.md


## ▶ Jalankan secara lokal
pip install -r requirements.txt
uvicorn main:app --reload

Endpoint:
- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/predict`

## 🌥 Deploy ke Render (recommended)
1. Push repo ke GitHub  
2. Buat layanan baru di Render → pilih "Web Service"  
3. Deploy dengan Dockerfile (Render auto-detect)  
4. Environment Variables:  
   - `GDRIVE_FILE_ID=1ykKcB6XbOsdI1_1SyyPuTZpw_d5RKC02`

Selesai!
