# schedule_utils.py
import os
import csv
import yaml
from functools import lru_cache

BASE_DIR = os.path.dirname(__file__) or "."
LABELS_PATH = os.getenv("LABELS_PATH", os.path.join(BASE_DIR, "labels.yaml"))
SCHEDULES_CSV = os.getenv("SCHEDULES_CSV", os.path.join(BASE_DIR, "schedules.csv"))

# helper mapping english->indonesian days (optional)
DAY_EN_TO_ID = {
    "Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu",
    "Thursday": "Kamis", "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu"
}

def _normalize_day(day_str: str):
    if not day_str:
        return ""
    parts = [p.strip() for p in day_str.replace(';', ',').split(',') if p.strip()]
    out = []
    for p in parts:
        # try map english words to id
        key = p.capitalize()
        iday = DAY_EN_TO_ID.get(key)
        if iday:
            out.append(iday)
        else:
            # accept Indonesian day as-is (capitalize first)
            out.append(p.capitalize())
    return ", ".join(out)

@lru_cache()
def load_label_mapping():
    if not os.path.exists(LABELS_PATH):
        print(f"[schedule_utils] Warning: labels.yaml not found at {LABELS_PATH}")
        return {}
    with open(LABELS_PATH, "r", encoding="utf-8") as f:
        mapping = yaml.safe_load(f) or {}
    # normalize keys/values
    return {str(k).strip(): str(v).strip() for k, v in mapping.items()}

@lru_cache()
def load_schedules():
    """
    Read schedules.csv into list of dicts. Normalize region_name and waste_category.
    """
    if not os.path.exists(SCHEDULES_CSV):
        print(f"[schedule_utils] Warning: schedules.csv not found at {SCHEDULES_CSV}")
        return []

    rows = []
    with open(SCHEDULES_CSV, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for r in reader:
            # normalize basic fields
            region = (r.get("region_name") or r.get("Wilayah") or r.get("Wilayah (Pr...ilayah)") or "").strip()
            waste_cat = (r.get("waste_category") or r.get("Kategori Sampah") or r.get("Kategori") or "").strip()
            pickup_day_raw = (r.get("pickup_day") or r.get("Hari Penjemputan") or r.get("pickup_day") or "").strip()
            pickup_day = _normalize_day(pickup_day_raw)
            rows.append({
                "region_id": r.get("region_id","").strip(),
                "region_name": region,
                "subregion": (r.get("subregion") or r.get("Kecamatan") or "").strip(),
                "waste_category": waste_cat,
                "pickup_day": pickup_day,
                "pickup_week_pattern": (r.get("pickup_week_pattern") or r.get("Pola Mingguan") or "").strip(),
                "notes": (r.get("notes") or r.get("catatan") or "").strip(),
                "start_date": (r.get("start_date") or "").strip(),
                "end_date": (r.get("end_date") or "").strip(),
                "language": (r.get("language") or "").strip()
            })
    return rows

def get_all_regions():
    rows = load_schedules()
    regions = []
    seen = set()
    for r in rows:
        name = r.get("region_name","")
        if name and name.lower() not in seen:
            seen.add(name.lower())
            regions.append(name)
    return sorted(regions)

def get_schedules_for_region(region_name: str):
    rows = load_schedules()
    out = [r for r in rows if r.get("region_name","").lower() == (region_name or "").lower()]
    return out

def get_category_from_label(label: str):
    mapping = load_label_mapping()
    # try exact first
    if label in mapping:
        return mapping[label]
    # try case-insensitive lookup
    for k, v in mapping.items():
        if k.lower() == (label or "").lower():
            return v
    return None

def get_schedule_for(region_name: str, category: str):
    if not region_name or not category:
        return None
    rows = get_schedules_for_region(region_name)
    for r in rows:
        if r.get("waste_category","").lower() == category.lower():
            return r
    return None