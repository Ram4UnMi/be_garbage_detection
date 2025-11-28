# YOLOv8 Garbage Detection - Local (ngrok friendly)

## Persiapan
1. Pastikan kamu punya Python 3.9/3.10.
2. Clone repo dan masuk folder backend.

## Install
pip install -r requirements.txt

## (Opsional) set .env
Jika ingin override default, buat file `.env` di folder `backend/`:
GDRIVE_FILE_ID=<file-id>
CONF_THRESHOLD=0.25


## Jalankan lokal
Server akan:
- Mengunduh model dari Drive (jika belum ada) — tunggu sampai muncul log "YOLO model berhasil dimuat".
- Siap menerima `POST /predict` (form-data `file`).

## Expose dengan ngrok (demo/public)
1. Install & autentikasi ngrok.
2. Jalankan: ngrok http 8000
3. Gunakan URL public ngrok untuk mengakses API, mis:
`https://abcd-12-34-56-78.ngrok.io/predict`

## Test curl
curl -X POST "https://<NGROK_URL>/predict" -F "file=@/path/to/test.jpg"