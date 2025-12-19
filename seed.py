import csv
from database import SessionLocal, engine
from models import Base, Schedule

# 1. Buat tabel di database (jika belum ada)
Base.metadata.create_all(bind=engine)

# 2. Fungsi membaca CSV
def seed_data():
    db = SessionLocal()
    
    # Cek apakah data sudah ada agar tidak duplikat
    if db.query(Schedule).first():
        print("Data sudah ada, skip seeding.")
        return

    print("Mulai import data dari schedules.csv...")
    
    with open('schedules.csv', mode='r', encoding='utf-8') as csvfile:
        # Menggunakan DictReader agar otomatis baca header
        reader = csv.DictReader(csvfile) 
        
        schedules_to_insert = []
        for row in reader:
            schedule = Schedule(
                region_id=int(row['region_id']),
                region_name=row['region_name'],
                subregion=row['subregion'],
                waste_category=row['waste_category'],
                pickup_day=row['pickup_day'],
                pickup_week_pattern=row['pickup_week_pattern'],
                notes=row['notes'],
                start_date=row['start_date'],
                end_date=row['end_date'],
                language=row['language']
            )
            schedules_to_insert.append(schedule)
        
        # Masukkan ke DB sekaligus (Bulk Insert) agar cepat
        db.add_all(schedules_to_insert)
        db.commit()
        print(f"Berhasil memasukkan {len(schedules_to_insert)} jadwal!")
    
    db.close()

if __name__ == "__main__":
    seed_data()